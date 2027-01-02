"""Spanish paragraph sources. Japanese and English are read-only references."""
import argparse
import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

import fit
import spanish

ROOT = Path(__file__).resolve().parents[1]
HOME = ROOT / "locales/es-419"
WORK = ROOT / "work/es-419"
QA = ROOT / "work/qa/es-419"
TERMS = json.loads((HOME / "terms.json").read_text(encoding="utf-8"))
NAMES = (ROOT / "glossary.md").read_text(encoding="utf-8").split("## Characters", 1)[1].split("## Places", 1)[0]
TERMS.extend(line.split("|")[2].strip() for line in NAMES.splitlines() if line.startswith("|") and line.count("|") >= 3)
CONTROL = re.compile(fit.CODES.pattern + r"|○○")
PROTECTED = "|".join([CONTROL.pattern, *map(re.escape, sorted(
    {t for t in TERMS if " " in t}, key=lambda t: (-len(t), t)))])
WORD = re.compile(r"(?:(?:" + PROTECTED + r")|[^ ])+")
ID_HASH = "88af317c7eea52bea4cc22a7140fe49a5cc2353ade8da8214abc29514fe559fc"


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key}")
        result[key] = value
    return result


def catalog():
    data = {}
    for entry, group in fit.entries():
        key = entry["id"]
        if key in data:
            raise ValueError(f"duplicate source ID {key}")
        data[key] = (entry, group, dict(source=digest(entry), state="pending", paragraphs=[]))
    if hashlib.sha256("\n".join(sorted(data)).encode()).hexdigest() != ID_HASH:
        raise ValueError("source ID inventory differs from English 1.0")
    seen = set()
    for path in sorted((HOME / "text").rglob("*.json")):
        rows = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
        if not isinstance(rows, dict):
            raise ValueError(f"{path}: expected an object keyed by ID")
        for key, row in rows.items():
            if key not in data or key in seen:
                raise ValueError(f"{path}: unknown or duplicate ID {key}")
            seen.add(key)
            entry, group, blank = data[key]
            if not isinstance(row, dict) or row.get("source") != blank["source"]:
                raise ValueError(f"{key}: stale source")
            data[key] = entry, group, row
    return data


def wrap(paragraph, units, chars=None):
    # Narrow the measure only while the line count stays constant. Avoid
    # leaving a single short word at the bottom of a dialogue box.
    best = fill(paragraph, units, chars)
    if "\n" in best:
        for room in range(units - 6, 0, -6):
            trial = fill(paragraph, room, chars)
            if trial.count("\n") != best.count("\n"):
                break
            best = trial
    return best


def fill(paragraph, units, chars):
    # Preserve intentional spacing except at a generated line break.
    out, end = [""], 0
    for token in WORD.finditer(paragraph):
        word = token.group()
        joined = out[-1] + paragraph[end:token.start()] + word
        end = token.end()
        if out[-1] and (fit.width(joined) > units or (chars and len(joined) > chars)):
            out.append(word)
        else:
            out[-1] = joined
    return "\n".join(out) + paragraph[end:]


# Space before the next column, including the widest numeric value.
MENU_LIMITS = {
    "boot.42b02c": 100, "boot.42b040": 100,
    "boot.42b04c": 100, "boot.42b058": 100, "boot.42b064": 100, "boot.42b070": 100,
    "boot.429278": 130, "boot.42928c": 130, "boot.4292c0": 82,
    "boot.429874": 108, "boot.42987c": 108, "boot.429884": 108, "boot.42988c": 108,
    "boot.42ab28": 81, "boot.42ab30": 81, "boot.42ab38": 81, "boot.42ab40": 81,
}


# The native PSP save formatter copies two bytes for each digit and leading
# space. An ASCII replacement copies a NUL into the time, HP or TP field.
SAVE_NUMBER_CELLS = {f"boot.{va:x}" for va in range(0x41E5CC, 0x41E5F8, 4)}


def render(entry, group, row):
    state = row.get("state")
    parts = row.get("paragraphs")
    if set(row) - {"source", "state", "paragraphs", "reason", "review"}:
        raise ValueError("unexpected fields")
    if state in ("pending", "retain", "kept"):
        reason = row.get("reason")
        if parts != [] or (state != "pending" and not (isinstance(reason, str) and reason.strip())):
            raise ValueError("pending/kept must have no text and kept needs a reason")
        if state != "pending" and set(entry["jp"]).intersection(spanish.SLOTS + spanish.RETIRED):
            raise ValueError("reserved character in retained source")
        return None
    if state not in ("draft", "approved") or not isinstance(parts, list) or not parts:
        raise ValueError("expected draft or approved paragraphs")
    if any(not isinstance(p, str) or "\r" in p or "\n" in p for p in parts):
        raise ValueError("use separate paragraphs for mandatory line breaks")
    raw = unicodedata.normalize("NFC", "\n".join(parts))
    if entry["id"] in SAVE_NUMBER_CELLS and raw != entry["jp"]:
        raise ValueError("keep the original two-byte save digit or padding space")
    if (not raw.strip() or re.search(r"[ぁ-ヿ一-鿿]", raw) or
            any(c != "\n" and ord(c) not in fit.widths() for c in raw)):
        raise ValueError("empty text or missing glyph")
    jp = entry["jp"]
    # The Spanish pickup patch passes the name as the only format argument.
    template = "%s" if entry["id"] in ("boot.422984", "boot.4275a0") else jp
    if CONTROL.findall(raw) != CONTROL.findall(template) or raw.count("%") != template.count("%"):
        raise ValueError("control codes or variables differ")
    if raw.count("#") != jp.count("#") and group.startswith("arena"):
        raise ValueError("arena line separators differ")
    units, _ = fit.limit(entry, group)
    if entry["id"] in MENU_LIMITS and fit.width(raw) > MENU_LIMITS[entry["id"]]:
        raise ValueError("menu label overlaps the next column")
    if group == "guide_body":
        units = min(units, 300)
    chars = fit.CHAR_LIMIT.get(group)
    if group == "recap":
        # The synopsis reader injects a gap after the 25th character of a line.
        chars = 25
    value = "".join(x if x in ("\n", "$p", "#") else wrap(x, units, chars)
                    for x in re.split(r"(\n|\$p|#)", raw))
    if group == "recap":
        value = value.rstrip("\n") + "\n"
        if len(value.splitlines()) > 128:
            raise ValueError("recap exceeds 128 lines")
    errors = fit.problems(entry, group, value)
    if errors:
        raise ValueError(", ".join(errors))
    return value


def review_id(row, value):
    return digest([row["source"], row["paragraphs"], value, row.get("reason")])


def validate(data, complete=False):
    output = {}
    counts = Counter()
    for key, (entry, group, row) in data.items():
        try:
            value = render(entry, group, row)
            if row["state"] in ("approved", "kept") and row.get("review") != review_id(row, value):
                raise ValueError("missing or stale review")
        except ValueError as exc:
            raise SystemExit(f"{key}: {exc}") from exc
        counts[row["state"]] += 1
        if value is not None:
            output[key] = value
    print(f"es-419: {len(data)} IDs, {dict(counts)}")
    if complete and (not data or counts["pending"] or counts["draft"] or counts["retain"]):
        raise SystemExit("Spanish release blocked: pending or unapproved IDs")
    return output


def media():
    import gfx
    import pmf_sub
    gfx.GFX = HOME / "gfx"
    pmf_sub.SUBS = gfx.GFX / "movie_subs"
    pmf_sub.MONTH_CARD = "Un mes después"
    pmf_sub.WORK = WORK / "movie"
    pmf_sub.IN, pmf_sub.OUT, pmf_sub.TMP = (pmf_sub.WORK / n for n in ("in", "out", "tmp"))
    files = [gfx.GFX / Path(p).name for p in gfx.MEMBERS.values()] + [gfx.GFX / "common.png"]
    files += [pmf_sub.SUBS / f"{mv}.tsv" for mv in pmf_sub.MOVIES]
    for path in files:
        if not path.is_file() or not path.stat().st_size:
            raise SystemExit(f"missing Spanish media: {path}")


def merge(path, data):
    """Import a completed extraction without overwriting an existing translation."""
    batch = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    if not isinstance(batch, dict) or not batch:
        raise ValueError("expected a nonempty batch")
    rows = {}
    for key, source in batch.items():
        if key not in data or not isinstance(source, dict):
            raise ValueError(f"unknown or malformed ID {key}")
        entry, group, previous = data[key]
        if previous["state"] != "pending" or source.get("source") != previous["source"]:
            raise ValueError(f"duplicate or stale {key}")
        row = dict(source)
        for field, expected in (("jp", entry["jp"]), ("en", entry["en"]), ("box", group)):
            if row.pop(field, None) != expected:
                raise ValueError(f"{key}: modified {field}")
        if row.get("state") == "pending":
            if row != previous:
                raise ValueError(f"{key}: mark the translation draft before importing")
            continue
        rows[key] = row
        data[key] = entry, group, row
    if not rows:
        raise ValueError("no translated entries")
    validate(data)
    dest = HOME / "text" / (path.stem + ".json")
    with dest.open("x", encoding="utf-8") as file:
        json.dump(rows, file, indent=2, ensure_ascii=False)
        file.write("\n")
    print(dest)


def run(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["split", "merge", "pairs", "check", "lint", "export", "chapters"])
    parser.add_argument("file", nargs="?", type=Path)
    parser.add_argument("--size", type=int, default=120)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--complete", action="store_true")
    args = parser.parse_args(argv)
    if args.size < 1:
        parser.error("expected positive size")
    try:
        data = catalog()
        if args.action == "merge":
            if not args.file:
                parser.error("merge requires an edited JSON batch")
            return merge(args.file, data)
        if args.file and args.action != "export":
            parser.error("unexpected input file")
    except (ValueError, FileExistsError) as exc:
        parser.error(str(exc))
    lines = validate(data, args.complete)
    if args.action == "chapters":
        import batches
        display = {k: lines.get(k, "[" + r["state"] + "] " + r.get("reason", ""))
                   for k, (_, _, r) in data.items()}
        return batches.chapters(ROOT / "docs/synopsis.md", args.out or QA / "story/chapters", display)
    WORK.mkdir(parents=True, exist_ok=True)
    if args.action == "split":
        dest = args.out or WORK / "batches"
        if dest.exists() and any(dest.glob("*.json")):
            parser.error("batch directory already contains JSON, use a fresh --out directory")
        dest.mkdir(parents=True, exist_ok=True)
        pending = [k for k, (_, _, r) in data.items() if r["state"] == "pending"]
        for i in range(0, len(pending), args.size):
            keys = pending[i:i + args.size]
            batch = {k: dict(data[k][2], jp=data[k][0]["jp"], en=data[k][0]["en"],
                             box=data[k][1]) for k in keys}
            (dest / f"b{i // args.size:03}.json").write_text(
                json.dumps(batch, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"{len(pending)} pending -> {dest}")
    if args.action in ("pairs", "export"):
        path = args.out or args.file or WORK / "review.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as out:
            for k, (e, g, r) in data.items():
                value = lines.get(k)
                record = dict(id=k, box=g, jp=e["jp"], en=e["en"], es=value,
                              state=r["state"], reason=r.get("reason"), review=review_id(r, value))
                print(json.dumps(record, ensure_ascii=False), file=out)
        print(path)
