"""The game's text as JSON in script/, and back into the files of the disc.

    python -X utf8 tools/text.py extract     write script/**/*.json; English, status and notes already there are kept
    python -X utf8 tools/text.py test        nothing missed, nothing changed, every string can be replaced (tools/check.py)

One function per format walks a file and hands every string to sub(id, raw, **about), which returns the bytes to put
there. Extraction and insertion are the same walk with another sub, so they cannot disagree. Layouts: docs/re/formats.md.

An entry: id, speaker and box where known, jp, en, and "bytes" where the space is fixed. A line break is \\n."""
import argparse
import spanish
import functools
import hashlib
import json
import mmap
import re
import struct
import sys
from pathlib import Path

import disc
import elf
import formats as f

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "script"
BOOT = "/PSP_GAME/SYSDIR/BOOT.BIN"
SPEAKERS, SPEAKER_COUNT = 0x49236C, 72  # { u32 name, u32 } by character id
POOL = 0x3F03B8, 0x436A50  # the executable's text; a callback name after it is the only other Japanese
# the executable's text by subject: first address, file
SECTIONS = [(0x3F03B8, "floors"), (0x3F0AD8, "items"), (0x411F68, "effects"), (0x412794, "enemies"),
            (0x414660, "artes"), (0x41D418, "names"), (0x41DA54, "titles"), (0x41E4D0, "rooms"), (0x41E700, "tactics"),
            (0x41F434, "menu1"), (0x423BC4, "skits"), (0x425C14, "skitlist"), (0x426C30, "menu2"),
            (0x42DE34, "charmake"), (0x42EC5C, "saves"), (0x430D38, "credits"), (0x4325C4, "arena")]
# modules with text of their own; elsewhere only float constants look like Japanese
MODULES = {"barbatos": (0x1297C, 0x12A00), "daos": (0x11C94, 0x11D00), "dem000": (0x14738, 0x14940),
           "ged000": (0x13C5C, 0x13CC0), "ptf000": (0x1E958, 0x1E9E0), "rutee": (0x1403C, 0x14060),
           "puzzle": (0x17440, 0x17950)}
DEBUG_ONLY = re.compile(r"/(facetest_|mapShip_x1)")
QDATA_FIELDS = {0x00: "title", 0x04: "category", 0x0E: "client", 0x20: "place"}


def japanese(s):
    return any(c >= 0x80 for c in s)


def scr(g, stem, sub, names=()):
    """A FaceChat script. Speaker and box come from the commands that use the string."""
    head, strings = f.parse_scr(g)
    w = struct.unpack_from(f"<{(len(head) - 16) // 2}H", head, 16)
    about = {}
    for i in range(len(w) - 2):
        op, a, b = w[i:i + 3]
        c = w[i + 3] if i + 3 < len(w) else 0xFFFF
        if op == 0x3E and a == 0 and c < len(strings) and b < 400:
            about.setdefault(c, {"speaker": names[b] if b < len(names) else f"#{b}", "box": "line"})
        elif op == 0x72 and a <= b < len(strings) and b - a < 8:
            for k in range(a, b + 1):
                about.setdefault(k, {"box": "choice"})
        elif op == 0x12E and a < len(strings) and c == 0xFFFF:
            about.setdefault(a, {"box": "row"})
        elif op == 0x2F1 and a < len(strings):
            about.setdefault(a, {"box": "notice"})
    new = [sub(f"{stem}.{i:03d}", s, **about.get(i, {"box": "other"})) if japanese(s) else s
           for i, s in enumerate(strings)]
    return f.build_scr(head, new)


def repoint(g, refs, sub, size_at=None):
    """Offsets into text: refs is [(position of the u32, what it is relative to, id, about)]. A string that fits its
    place stays there, a longer one goes to the end of the file; every offset to it follows."""
    b, place = bytearray(g), {}
    for pos, base, id_, about in refs:
        at = base + struct.unpack_from("<I", g, pos)[0]
        if at not in place:
            s = g[at:g.index(b"\0", at)]
            new = sub(id_, s, **about) if japanese(s) else s
            place[at] = at
            if len(new) <= len(s):
                b[at:at + len(s)] = new.ljust(len(s), b"\0")
            else:
                b += bytes(-len(b) % 4)
                place[at] = len(b)
                b += new + b"\0"
        struct.pack_into("<I", b, pos, place[at] - base)
    if size_at is not None:
        struct.pack_into("<I", b, size_at, len(b))
    return bytes(b)


def idtable(g, doc, sub):
    refs, i = [], 0
    while (off := struct.unpack_from("<I", g, i + 2)[0]) != 0xFFFFFFFF:
        refs.append((i + 2, 0, f"{doc}.{off:05x}", {"box": doc}))
        i += 6
    return repoint(g, refs, sub)


def guide(g, doc, sub):
    n = struct.unpack_from("<I", g, 0)[0]
    refs = [(0x20 + 0x20 * i + o, 0, f"guide.{i:03d}{k[0]}", {"box": f"guide_{k}"})
            for i in range(n) for o, k in ((0x18, "title"), (0x1C, "body"))]
    data = bytearray(repoint(g, refs, sub))
    # The viewer reads exactly the row count at +0x10, even after repointing.
    for base in range(0x20, 0x20 * (n + 1), 0x20):
        start = struct.unpack_from("<I", data, base + 0x1C)[0]
        rows = 1 + data.count(b"\n", start, data.index(0, start))
        struct.pack_into("<I", data, base + 0x10, rows)
    return bytes(data)


def qdata(g, doc, sub):
    pool = struct.unpack_from("<I", g, 8)[0]
    refs, i = [], 0x14
    while True:
        at = pool + struct.unpack_from("<I", g, i)[0]
        if not (pool <= at < len(g) and at % 4 == 0 and g[at] and (at == pool or not g[at - 1])):
            break
        for o, k in QDATA_FIELDS.items():
            v = struct.unpack_from("<I", g, i + o)[0]
            if v != 0xFFFFFFFF:
                refs.append((i + o, pool, f"quest.{v:04x}", {"box": f"quest_{k}"}))
        i += 76
    assert i == 0x14 + 76 * 474, i
    return repoint(g, refs, sub, size_at=12)


def recap(g, stem, sub):
    parts = g.split(b"\0")
    return b"\0".join(sub(f"recap.{stem}.{i}", s, box="recap_title" if i == 0 else "recap") if japanese(s) else s
                      for i, s in enumerate(parts))


def labels(g, doc, sub):
    """Dungeon rooms: 0x38-byte records from 0x10, each with three string offsets, the label first; the strings end the
    file and nothing else points at them. The original repeats equal strings; here each is stored once."""
    first, end = struct.unpack_from("<II", g, 0)
    if first != 0x10 or not g[12] or end != 0x10 + 0x38 * g[12]:
        return g
    refs, changed = [], False
    for p in range(0x10, end, 0x38):
        for k in range(3):
            at = struct.unpack_from("<I", g, p + 4 * k)[0]
            s = g[at:g.index(b"\0", at)]
            new = sub("label." + hashlib.md5(s).hexdigest()[:6], s, box="label") if k == 0 and japanese(s) else s
            changed |= new != s
            refs.append((p + 4 * k, at, new))
    if not changed:
        return g
    b, place = bytearray(g[:min(at for _, at, _ in refs)]), {}
    for pos, _, s in refs:
        if s not in place:
            place[s] = len(b)
            b += s + b"\0"
        struct.pack_into("<I", b, pos, place[s])
    return bytes(b).ljust(len(g), b"\0")


@functools.lru_cache(4)
def parsed(b):
    return elf.Elf(b)


def section(va):
    return [name for at, name in SECTIONS if at <= va][-1]


def executable(b, stem, sub, span=POOL, *, pickup_formats=False):
    e, new = parsed(b), {}
    for va in e.strings(*span):
        s, about = e.raw(va), {"box": section(va) if stem == "boot" else stem}
        if e.fixed(va):
            about["bytes"] = len(s)
        elif stem != "boot" and va in e.pairs:  # a small module has no free room in reach of its code
            about["bytes"] = e.slot(va) - 1
        t = sub(f"{stem}.{va:x}", s, **about)
        if t != s:
            new[va] = t
    if pickup_formats:
        import pickups
        return pickups.insert(e, new)
    return e.replace(new)[0] if new else bytes(b)


def speakers(boot):
    e = parsed(boot)
    return [e.raw(e.u32(SPEAKERS + 8 * i)).decode(f.ENC) for i in range(SPEAKER_COUNT)]


def script_id(path):
    """The id stem of a script: its file name, with npc_ in front for the npc folder's own version."""
    stem = path.rsplit("/", 1)[1][:-4]
    return stem if "/facechat/" in path else f"{path.split('/')[3]}_{stem}"


def visit(path, g, sub, names=()):
    """New contents for one innermost file, or None when the format holds no text."""
    name = path.rsplit("/", 1)[1]
    if g[:8] == b"FaceChat":
        return None if DEBUG_ONLY.search(path) else scr(g, script_id(path), sub, names)
    if "/dungeon/" in path and name.endswith(".bin") and len(g) > 16:
        return labels(g, name, sub)
    if "/quest/oldata.bin/" in path:
        return recap(g, name[:-4], sub)
    if path.endswith("/quest/qtext.arc/0000.bin"):
        return idtable(g, "qtext", sub)
    for file, fn in (("qsummary", idtable), ("guide", guide), ("qdata", qdata)):
        if path.endswith(f"/quest/{file}.bin"):
            return fn(g, file, sub)
    if name.endswith(".prx") and name[:-4] in MODULES:
        return executable(g, name[:-4], sub, MODULES[name[:-4]])


def document(id_, box):
    """The JSON file an entry lives in, relative to script/."""
    stem = id_.split(".")[0]
    if stem == "boot":
        return f"system/{box}"
    if stem in MODULES:
        return f"modules/{stem}"
    if stem in ("quest", "qtext", "qsummary", "guide", "recap", "label"):
        return f"quests/{stem}" if stem != "label" else "system/labels"
    kind = re.match(r"npc_|ev|cv|sq|gv|map", stem)
    folder = {"ev": "story", "cv": "skits", "sq": "sidequests", "gv": "gameshow", "map": "maps", "npc_": "npc"}
    return f"{folder[kind.group()] if kind else 'other'}/{stem}"


@functools.cache
def sources():
    """[(path, unpacked bytes)] of every file that can hold text, the executable first."""
    return [(p, g) for p, g in _sources() if not p.endswith(".ppt")]


def _sources():
    with open(disc.original()[0], "rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        files = [r for r in disc.listing(m)]
        for path, lba, size, _ in sorted(files, key=lambda r: r[0] != BOOT):
            if path == BOOT:
                yield path, m[lba * disc.SECTOR:lba * disc.SECTOR + size]
            elif textual(path):
                yield from f.walk(m[lba * disc.SECTOR:lba * disc.SECTOR + size], path)


def textual(path):
    return "/USRDIR/" in path and (path.endswith((".scr", ".prx")) or disc.packed(path)
                                   and any(d in path for d in ("/facechat/", "/npc/", "/dungeon/", "/quest/")))


def decode(s):
    t = s.decode(f.ENC)
    assert t.encode(f.ENC) == s
    return t


def collect():
    """{document: {id: entry}} from the original disc. Two npc scripts equal to the facechat one are kept once."""
    docs, names, scripts, seen = {}, [], {}, {"files": 0}

    def run(path, g, keep=True):
        got = []

        def sub(id_, s, **about):
            t = decode(s)
            nl = "\r\n" if g[:8] == b"FaceChat" else "\n"
            assert "\n" not in t.replace(nl, "") and "\r" not in t.replace(nl, ""), (path, id_, t)
            got.append({"id": id_, **about, "jp": t.replace("\r\n", "\n"), "en": ""})
            return s

        new = visit(path, g, sub, names)
        if new is not None:
            assert new == g, f"{path} changed with no edits"
            seen["files"] += 1
        return got

    waiting = []
    for path, g in sources():
        if path == BOOT:
            names[:] = speakers(g)
            entries = []
            executable(g, "boot", lambda id_, s, **about: entries.append(
                {"id": id_, **about, "jp": decode(s), "en": ""}) or s)
        elif g[:8] == b"FaceChat" and "/facechat/" not in path:
            waiting.append((path, g))
            continue
        else:
            entries = run(path, g)
            if g[:8] == b"FaceChat":
                scripts[path.rsplit("/", 1)[1]] = g
        for e in entries:
            old = docs.setdefault(document(e["id"], e["box"]), {}).setdefault(e["id"], e)
            assert old["jp"] == e["jp"], (path, e, old)
    for path, g in waiting:
        if scripts.get(path.rsplit("/", 1)[1]) != g:
            for e in run(path, g):
                docs.setdefault(document(e["id"], e["box"]), {})[e["id"]] = e
    return docs, seen["files"]


def load():
    """{id: entry} of everything in script/."""
    out = {}
    for path in sorted(SCRIPT.rglob("*.json")):
        for e in json.loads(path.read_text(encoding="utf-8")):
            assert e["id"] not in out, f"{e['id']} twice"
            out[e["id"]] = e
    return out


def extract():
    kept = load() if SCRIPT.exists() else {}
    docs, _ = collect()
    count = 0
    for name, entries in docs.items():
        for id_, e in entries.items():
            old = kept.pop(id_, None)
            if old and old["jp"] == e["jp"]:
                e.update({k: v for k, v in old.items() if k in ("en", "status", "notes")})
            elif old and old.get("en"):
                raise SystemExit(f"{id_}: the Japanese changed under a translation")
            count += 1
        path = SCRIPT / f"{name}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(list(entries.values()), ensure_ascii=False, indent=1) + "\n", encoding="utf-8",
                        newline="\n")
    assert not any(e.get("en") for e in kept.values()), "translated entries are no longer in the game"
    print(f"{count} entries in {len(docs)} files")


class Insert:
    """The sub that puts English in. text(entry) gives the string for an entry, or None to leave the Japanese."""

    def __init__(self, entries, text=lambda e: e["en"] or None):
        self.entries, self.text, self.used = entries, text, set()

    def __call__(self, id_, s, **about):
        e = self.entries.get(id_)
        if e is None and id_.startswith("npc_"):  # the facechat folder's script, word for word
            e = self.entries.get(id_[4:])
        t = self.text(e) if e else None
        if t is None:
            return s
        self.used.add(e["id"])
        if about["box"] in ("line", "choice", "row", "notice", "other"):
            t = t.replace("\n", "\r\n")
        return spanish.encode(t)


def leftovers(docs):
    """Kana outside what the extractor knows, over the sources: {place: text}. The developers' datamake.pl is on the
    disc many times; vdパワーコールバック names a power callback for the system."""
    kana = re.compile(rb"(?:\xa4[\xa1-\xf3]|\xa5[\xa1-\xf6]|\xa1\xbc){3}")
    known = {e["jp"].replace("\n", nl).encode(f.ENC) for d in docs.values() for e in d.values() for nl in ("\n", "\r\n")}
    known.add("vdパワーコールバック".encode(f.ENC))
    out = {}
    for path, g in sources():
        if DEBUG_ONLY.search(path) or path.endswith(".pl"):
            continue
        at = 0
        while m := kana.search(g, at):
            end = g.find(b"\0", m.end())
            end = len(g) if end < 0 else end
            start = g.rfind(b"\0", 0, m.start()) + 1
            s, at = g[start:end], end
            if elf.TEXT.fullmatch(s) and s not in known:
                out[f"{path.split('USRDIR')[-1]}@{start:x}"] = s.decode(f.ENC, "replace")
    return out


def test():
    """Exits 1 unless script/ matches the disc, no kana is left out, and every string takes a longer one."""
    docs, files = collect()
    have, want = load(), {i: e for d in docs.values() for i, e in d.items()}
    stale = [i for i in want.keys() | have.keys() if have.get(i, {}).get("jp") != want.get(i, {}).get("jp")]
    left = leftovers(docs)
    marker = Insert(want, lambda e: ("%s %s" % (e["id"], e["jp"]))[:e.get("bytes", 9999) // 2])
    wrong, names = 0, ["?"] * SPEAKER_COUNT
    for path, g in sources():
        got = {}
        sub = lambda id_, s, **about: got.setdefault(id_, s)
        new = executable(g, "boot", marker) if path == BOOT else visit(path, g, marker, names)
        if new is None or new == g:
            continue
        if path == BOOT:  # moved strings have new addresses: follow the pointers instead
            a, b = parsed(g), elf.Elf(new)
            for va in a.strings(*POOL):
                wrong += sum(b.raw(b.u32(p)) != marker(f"boot.{va:x}", a.raw(va), box="x") for p in a.words.get(va, ()))
        elif not path.endswith(".prx"):
            order = []
            visit(path, g, lambda i, s, **k: order.append(marker(i, s, **k)) or s, names)
            again = []
            visit(path, new, lambda i, s, **k: again.append(s) or s, names)
            wrong += again != order
    unused = want.keys() - marker.used
    print(f"text: {len(want)} entries, {files} files unchanged by an empty pass; {len(stale)} stale {stale[:5]}; "
          f"{len(left)} strings left out {list(left.items())[:12]}; {wrong} wrong after replacing all; "
          f"{len(unused)} never placed {sorted(unused)[:5]}")
    return not (stale or left or wrong or unused)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["extract", "test"])
    if ap.parse_args().what == "extract":
        extract()
    else:
        sys.exit(not test())


if __name__ == "__main__":
    main()
