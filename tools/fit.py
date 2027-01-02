"""Does a line fit its box? Widths are the game's own: it draws with a table of 473 character widths in the executable.

    python -X utf8 tools/fit.py measure          after `jump.py regen --texts` on the marker disc: docs/fields.tsv
    python -X utf8 tools/fit.py shots            copy the shots docs/boxes.tsv names from work/qa/jump to docs/boxes/
    python -X utf8 tools/fit.py export OUT.tsv   id, group, jp, en of every entry, for the skill's boxes.py
    python -X utf8 tools/fit.py check            every box has a row and a shot; the Japanese fits (calibration); so
                                                 does all English

Unit: 1/20 of the text size, so pixels = units * size / 20. docs/boxes.tsv: one row per box, line_max in units.
A line may be as wide as its box or as its own Japanese, whichever is more. `own` = labels on no screen we toured:
only their Japanese width is known to fit."""
import argparse
import functools
import json
import re
import shutil
import struct
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import text

ROOT = Path(__file__).resolve().parents[1]
BOXES, FIELDS, SHOTS = ROOT / "docs/boxes.tsv", ROOT / "docs/fields.tsv", ROOT / "docs/boxes"
JUMP = ROOT / "work/qa/jump"
WIDTHS_AT, WIDTHS = 0x4A8B4C, 473        # { u16 character, u8, u8 width }, sorted
TITLES = 0x318F5C, 0x319138
ITEMS = 0x2F9400, 0x30F220               # the item table
SPEAKERS = 0x4261E8, 0x4264B0            # names shown over the dialogue
ARENA = 0x366D00, 0x3689A0               # the arena's missions: { name, text } rows of 36 bytes
PEERS = 230                              # no more than this from the rest of a table: see peers()
MUSIC = 0x434BB8, 0x4353C1                # battle music: game#track
ENEMIES = 0x413000                       # the first name after the effects' texts
SAME = {"boot.4272bc": "boot.4272ac"}     # not drawn on the tour, but a row of the same menu (the ship's floors)
# The game's scrolling text panels clip lines before the measured Japanese field edge (seen in the QA tour).
EN_LIMIT = {"recap": 300, "guide_body": 335, "qsummary": 330}
# shop_compare: the texture extends behind other columns. Reserve four digits
# at x108 after the equip labels (x44), Old at x225 and the shop border at x364.
COMPARE_LIMIT = {
    "boot.42b02c": 96, "boot.42b040": 96,
    "boot.42b04c": 96, "boot.42b058": 96, "boot.42b064": 96, "boot.42b070": 96,
    "boot.429278": 145, "boot.42928c": 145, "boot.4292c0": 75,
    # Status shows a craft, its proficiency (100.00), and its rank in separate columns.
    "boot.429874": 92, "boot.42987c": 92, "boot.429884": 92, "boot.42988c": 92,
    "boot.42ab28": 64, "boot.42ab30": 64, "boot.42ab38": 64, "boot.42ab40": 64,
}
# Quest summaries are copied into 32-byte line buffers: a 32nd character is lost (a period vanished).
CHAR_LIMIT = {"qsummary": 31}
CODES = re.compile(r"%[-+ 0#]*\d*(?:\.\d+)?[a-zA-Z%]|\$[A-Za-z]")
NAME = "プレイヤー"                       # stands in for ○○, the player's name (5 characters at most by default)
BY_BOX = {"line": "dialogue", "other": "dialogue", "qtext": "window", "label": "label", "row": "own"}
PLAIN = {"floors": "place", "names": "name", "credits": "credits", "skits": "skit_title", "skitlist": "skit_list", "enemies": "enemy_name"}
PAIRS = {"items": "item", "artes": "arte", "titles": "title"}


@functools.cache
def widths():
    b = text.sources()[0][1]
    w = {row[0]: max(6, row[2]) for row in struct.iter_unpack("<HBB", b[WIDTHS_AT + 0xC0:][:4 * WIDTHS])}
    return w | {0x20: 8, 0x3000: 8}      # as build.patch() leaves them


def width(line):
    """Units of one line. Values the game fills in (%s, $M) count nothing: the Japanese has them too."""
    line = CODES.sub("", line).replace("○○", NAME)
    return sum(widths().get(ord(c), 20) for c in line)


def lines(s):
    """As drawn: $p starts a new page (quest talk), # a new line (arena)."""
    return re.split(r"\n|\$p|#", s.replace("\r", ""))


def page_lines(s):
    return max(len(lines(p)) for p in s.split("$p"))


@functools.cache
def second_columns():
    """Addresses of descriptions: the string pointed to right after a name, or after an item's name and reading."""
    e = text.parsed(text.sources()[0][1])
    at = pointers()
    # titles are { name, text, effect } rows with nothing in between
    return {va for va, ps in e.words.items()
            if any((p - TITLES[0]) % 12 if TITLES[0] <= p <= TITLES[1] else p - 4 in at and p + 4 not in at for p in ps)}


@functools.cache
def pointers():
    """{address of a pointer: the string of the executable's text it points to}"""
    e = text.parsed(text.sources()[0][1])
    return {p: va for va, ps in e.words.items() if text.POOL[0] <= va < text.POOL[1] for p in ps}


@functools.cache
def arena():
    """{address: box} of the arena missions' names and texts"""
    at = pointers()
    rows = [p for p in at if ARENA[0] <= p < ARENA[1] and p + 4 in at and p - 4 not in at]
    return {at[p + 4]: "arena_text" for p in rows} | {at[p]: "arena_name" for p in rows}


@functools.cache
def readings():
    """{id: id of its name}: items are { name, name in katakana (to sort by), text }. A reading gets its name's English."""
    at = pointers()
    rows = [(at[p], at[p + 4]) for p in at if ITEMS[0] <= p < ITEMS[1] and p + 4 in at and p + 8 in at
            and p - 4 not in at and p + 12 not in at]
    names = {name for name, _ in rows}
    return {f"boot.{r:x}": f"boot.{name:x}" for name, r in rows if r not in names}


@functools.cache
def fields():
    if not FIELDS.exists():
        return {}
    return {r[0]: r[1] for r in (x.split("\t") for x in FIELDS.read_text(encoding="utf-8").splitlines()[1:])}


_INFERRED = {}


def _infer(vas, group):
    _INFERRED.update({va: group for va in vas})


_infer((0x41F534, 0x42160C), "field_192x24_12")             # Give prompt, Class label
_infer((0x41F72C, 0x41F740, 0x41F74C, 0x41F758), "speaker")  # character labels
_infer((0x42077C, 0x420794, 0x42079C, 0x4207A0, 0x4207A4, 0x4207A8, 0x4207AC, 0x4207B0, 0x4207B4,
        0x4207BC, 0x4207C0, 0x4207C8, 0x4207CC, 0x4207D4, 0x4207D8, 0x420804, 0x420814,
        0x42255C, 0x422564, 0x42256C), "field_256x24_12")   # equipment slots, weapon types, battle tags
_INFERRED.update({va: "place" for va in (
    0x411F68, 0x411F74, 0x411F84, 0x411F90, 0x411F9C, 0x411FAC, 0x411FBC, 0x411FC4,
    0x411FD4, 0x411FE8, 0x412000, 0x412010, 0x412020,  # dungeon name list
    0x42169C, 0x4216A8, 0x4216B4, 0x4216C4, 0x4216D4, 0x421700, 0x421728, 0x426C94,
    0x426C30, 0x426C5C, 0x426CC4, 0x426E24, 0x426E58, 0x426E84, 0x426EC4, 0x426F04,
    0x426F38, 0x426F70, 0x426FAC, 0x426FDC, 0x427008,
    0x42B56C, 0x42B57C, 0x42B59C, 0x42B5A8, 0x42B5B8, 0x42B5C8, 0x42B5FC, 0x42B604)})
_infer((0x435BEC, 0x435BF8, 0x435C08, 0x435C28, 0x435C34, 0x435C44, 0x435C54, 0x435C7C,
        0x435C88, 0x435C90), "arena_name")                   # arena mission locations
_infer((0x427040, 0x427060, 0x427080, 0x4271A0, 0x4271A8, 0x4271B0, 0x427674), "label")
_infer((0x41E4E8, 0x41E4FC, 0x41E520, 0x41E530, 0x41E540, 0x41E56C, 0x41E588, 0x41E598, 0x41E5A8,
        0x41E5E0, 0x41E5E4, 0x41E5E8, 0x41E5EC, 0x41E5F0), "field_256x24_12")  # ship rooms
_infer((0x428220, 0x428228, 0x428230, 0x428270, 0x428278, 0x42827C, 0x428280, 0x428284, 0x428288,
        0x4282B8, 0x4296E8, 0x429C50, 0x429C64, 0x42A40C, 0x42A62C, 0x42A634, 0x42A63C, 0x42A644,
        0x42A720, 0x42A784, 0x42AAFC, 0x42AB04, 0x42AB0C, 0x42C424, 0x42C430, 0x42C444, 0x42C554,
        0x42C580, 0x42C5A8, 0x42CB0C, 0x42CBDC), "field_256x24_12")
_infer((0x428260, 0x428268), "field_320x24_12")
_infer((0x428FB4, 0x4291C0, 0x429270, 0x429278, 0x429284, 0x42928C, 0x4292C0, 0x4292CC, 0x429314,
        0x4293A8, 0x4293EC, 0x4294BC, 0x4294C8), "field_192x24_14")
_infer((0x42F9CC,), "field_512x24_12")
_infer((0x4293A0, 0x4293E0), "field_128x24_12")  # Gear and Result pane headings


def inferred(stem, va):
    """Labels on screens the marker tour did not open: the measured field of the list or panel they sit in."""
    return _INFERRED.get(va, "")


def group(e, folder):
    """The box an entry is drawn in. folder: script/ subfolder and, in system/, the file: 'story', 'system/items'."""
    box, (top, _, stem) = e.get("box", ""), folder.partition("/")
    if top in ("maps", "npc"):
        return {"line": "window", "other": "place", "notice": "window"}.get(box, "own")
    if top == "modules":
        if box in ("barbatos", "daos", "ged000"):
            return "arte_name"          # boss arte announcements in the battle banner
        if box == "puzzle":
            va = int(e["id"].split(".")[1], 16)
            if 0x17780 <= va <= 0x17850:
                return "puzzle_list"     # Spirit Shard list in the library's spirits menu
            if 0x17860 <= va <= 0x1792C:
                return "puzzle_place"    # dungeon name under that list
            if va in (0x17714, 0x17938):
                return "puzzle_prompt"   # top-right button prompts of that menu
        return "own"
    if top != "system" or box == "label":
        return BY_BOX.get(box, box)
    va = int(e["id"].split(".")[1], 16)
    if stem == "charmake":
        # Character creation: each 16-byte class record starts with its name.
        if va in {pointers()[p] for p in range(0x4995B0, 0x4996A0, 16)}:
            return "creation_class"
        if va in (0x42EA5C, 0x42EA68, 0x42EA74):
            return "creation_label"
    if SPEAKERS[0] <= va < SPEAKERS[1]:
        return "speaker"
    if va in arena():
        return arena()[va]
    if MUSIC[0] <= va < MUSIC[1]:
        return "music"
    if stem in PAIRS:
        return PAIRS[stem] + ("_text" if va in second_columns() else "_name")
    if stem == "enemies" and va < ENEMIES:   # the rest of the effects
        return "own"
    if stem == "tactics":
        return "tactic_text" if e["jp"].endswith("。") else "tactic_name"
    if stem in PLAIN:
        return PLAIN[stem]
    return fields().get(SAME.get(e["id"], e["id"])) or inferred(stem, va) or "own"


def entries():
    """[(entry, group)] of the whole script."""
    out = []
    for path in sorted((ROOT / "script").rglob("*.json")):
        top = path.parent.name
        folder = f"{top}/{path.stem}" if top == "system" else top
        out += [(e, group(e, folder)) for e in json.loads(path.read_text(encoding="utf-8"))]
    return out


@functools.cache
def boxes():
    rows = [x.split("\t") for x in BOXES.read_text(encoding="utf-8").splitlines() if x and not x.startswith("#")]
    return {r[0]: dict(limit=int(r[2]), shot=r[3], lines=int(r[4]), note=r[5]) for r in rows}


@functools.cache
def peers():
    """{address: units} for text on no toured screen: the widest Japanese (at most PEERS) or the measured field of the
    rows around it in the same table (pointers at one even distance), since a table is drawn in one kind of box."""
    jp = {int(e["id"][5:], 16): max(map(width, lines(e["jp"]))) for e, _ in entries() if e["id"].startswith("boot.")}
    seen = {int(i[5:], 16): boxes()[b]["limit"] for i, b in fields().items() if b in boxes()}
    ps, out = sorted(p for p, va in pointers().items() if va in jp), {}
    for step in (4, 8, 12, 16, 32, 48):
        at, done = set(ps), set()
        for p in ps:
            if p in done or p - step in at:
                continue
            run = [p]
            while run[-1] + step in at:
                run.append(run[-1] + step)
            done |= set(run)
            if len(run) < 4:
                continue
            rows = [pointers()[q] for q in run]
            known = [seen[v] for v in rows if v in seen]
            units = min(PEERS, max(min(known, default=0), max(jp[v] for v in rows)))
            for v in rows:
                out.setdefault(v, units)
    return out


def en_limit(g):
    """Width units allowed for English in group g (a tighter clip cap for the scrolling text panels)."""
    return min(boxes()[g]["limit"], EN_LIMIT.get(g, 1 << 30))


def limit(e, g):
    """(units per line, lines) an entry may use."""
    jp = 0 if g == "dialogue" else max(map(width, lines(e["jp"])))   # it wraps there: the original's 386 did too
    if g == "own" and e["id"].startswith("boot."):
        jp = max(jp, peers().get(int(e["id"][5:], 16), 0))
    units = max(en_limit(g), jp)
    if g in EN_LIMIT:
        units = min(units, EN_LIMIT[g])
    if e["id"] in COMPARE_LIMIT:
        units = min(units, COMPARE_LIMIT[e["id"]])
    return units, max(boxes()[g]["lines"], page_lines(e["jp"]))


SAVE_NUMBER_CELLS = {f"boot.{va:x}" for va in range(0x41E5CC, 0x41E5F8, 4)}


def problems(e, g, en):
    """What does not fit about en."""
    units, count = limit(e, g)
    out = [f"line {i} is {width(x)} wide, {units} fit: {x}" for i, x in enumerate(lines(en), 1) if width(x) > units]
    if g in CHAR_LIMIT:
        out += [f"line {i} has {len(x)} characters, {CHAR_LIMIT[g]} fit: {x}"
                for i, x in enumerate(lines(en), 1) if len(x) > CHAR_LIMIT[g]]
    if page_lines(en) > count:
        out.append(f"{page_lines(en)} lines, {count} fit")
    if "bytes" in e and len(en.encode("euc_jp", "replace")) > e["bytes"]:
        out.append(f"over {e['bytes']} bytes: the game copies this string into a fixed place")
    # The native save formatter at 0x54b8 copies two bytes per digit or
    # leading space. A one-byte replacement copies its NUL into the number.
    if e.get("id") in SAVE_NUMBER_CELLS and en != e["jp"]:
        out.append("keep the original two-byte save digit or padding space")
    return out


def guide_layout(entry, value):
    """The guide draws characters after the first 25 on a separate 64-unit texture."""
    if not value or entry["box"] != "guide_body":
        return value

    def fits(line):
        return len(line) <= 29 and width(line[25:]) <= 60 and width(line) <= EN_LIMIT["guide_body"]

    original = value.split("\n")
    if len(original) <= 12 and all(len(line) <= 25 and fits(line) for line in original):
        return value
    # Avoid splitting words across textures unless the page needs the extra room.
    # Row 13 falls below the frame and the detail panel does not scroll.
    for limit in range(25, 30):
        rows = [""]
        for word in value.split():
            candidate = (rows[-1] + " " + word).strip()
            if len(candidate) <= limit and fits(candidate):
                rows[-1] = candidate
            elif fits(word):
                rows.append(word)
            else:
                raise ValueError(f"{entry['id']}: guide word too wide: {word}")
        if len(rows) <= 12:
            return "\n".join(rows)
    raise ValueError(f"{entry['id']}: guide exceeds 12 rows")


def wrap(s, units, count):
    """Break English at spaces into as few lines as fit, then as even as possible (no lone last word)."""
    def fill(room):
        out = [""]
        for word in s.split(" "):
            joined = f"{out[-1]} {word}" if out[-1] else word
            if width(joined) <= room or not out[-1]:
                out[-1] = joined
            else:
                out.append(word)
        return out
    best = fill(units)
    if len(best) <= count:
        for room in range(units - 5, 0, -5):
            tried = fill(room)
            if len(tried) > len(best) or max(map(width, tried)) > units:
                break
            best = tried
    return "\n".join(best)


def measure():
    """Which texture each menu label was drawn into on the marker tour: beyond its width nothing is drawn."""
    known = {e["id"].removeprefix("boot."): e["id"] for e, _ in entries() if e["id"].startswith("boot.")}
    seen = defaultdict(dict)
    for log in sorted(JUMP.glob("*/texts.json")):
        for s, (w, h, size) in json.loads(log.read_text(encoding="utf-8")).items():
            for i in re.findall(r"\[([0-9a-f]{6})\]", s):
                if i in known:
                    seen[known[i]][w, h, size] = log.parent.name
    out = ["id\tbox\tscene"]
    for i, places in sorted(seen.items()):
        (w, h, size), scene = min(places.items(), key=lambda p: p[0][0])   # several screens: the narrowest counts
        out.append(f"{i}\tfield_{w}x{h}_{size}\t{scene}")
    FIELDS.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(seen)} labels seen, {len(set(x.split(chr(9))[1] for x in out[1:]))} kinds of field")


def shots():
    from PIL import Image
    SHOTS.mkdir(exist_ok=True)
    for g, b in boxes().items():
        src = JUMP / Path(b["shot"]).stem.replace("--", "/")
        if src.with_suffix(".png").exists():
            Image.open(src.with_suffix(".png")).convert("P", palette=Image.ADAPTIVE, colors=64).save(ROOT / b["shot"], optimize=True)
        elif not (ROOT / b["shot"]).exists():
            print("no shot for", g, src)


def export(out):
    esc = lambda s: s.replace("\r", "").replace("\n", "\\n").replace("\t", " ")  # noqa: E731
    Path(out).write_text("".join(f"{e['id']}\t{g}\t{esc(e['jp'])}\t{esc(e.get('en') or '')}\n" for e, g in entries()),
                         encoding="utf-8", newline="\n")


def check():
    todo, bad, over, count = entries(), [], defaultdict(list), defaultdict(int)
    for e, g in todo:
        count[g] += 1
        if g not in boxes():
            bad.append(f"{e['id']}: box {g} is not in docs/boxes.tsv")
            continue
        if boxes()[g]["limit"] and any(width(x) > boxes()[g]["limit"] for x in lines(e["jp"])):
            over[g].append(e["id"])
        if e.get("en"):
            bad += [f"{e['id']} ({g}): {p}" for p in problems(e, g, e["en"])]
    for g, ids in over.items():
        if len(ids) > max(3,count[g] // 50):      # a few odd lines are the original's own overflow
            bad.append(f"{g}: {len(ids)} of {count[g]} Japanese entries do not fit, so the limit is wrong: {ids[:4]}")
    tsv = ROOT / "work/text.tsv"
    export(tsv)
    gate = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/skill.py"), "boxes.py", str(tsv), str(BOXES),
                           "--root", str(ROOT)], capture_output=True, text=True, encoding="utf-8")
    if gate.returncode:
        bad.append(gate.stdout + gate.stderr)
    print("\n".join(bad[:60]))
    print(f"fit: {len(todo)} entries in {len(count)} boxes, {count['own']} of them only by their Japanese width; "
          f"{sum(map(len, over.values()))} Japanese lines past their box; {len(bad)} problems")
    return not bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["measure", "shots", "export", "check"])
    ap.add_argument("out", nargs="?")
    a = ap.parse_args()
    if a.what == "export":
        return export(a.out)
    sys.exit({"measure": measure, "shots": shots, "check": check}[a.what]() is False)


if __name__ == "__main__":
    main()
