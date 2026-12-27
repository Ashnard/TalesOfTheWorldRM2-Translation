"""Which script strings did the QA tour actually show?  Every entry must be shown in a scene's texts.json
from the marker tour, or listed in the waiver file with a reason.

    python -X utf8 tools/textcover.py work/qa/cover build/strings.tsv --waive docs/text_unshown.tsv

Marker-build text logs contain `[id]` or `[hex]` tags for each string drawn; both are collected here.
A waiver line is `id<TAB>reason` (or `id reason`). Exit 1 when any entry is neither shown nor waived."""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batches

ROOT = Path(__file__).resolve().parents[1]
TAG = re.compile(r"\[([0-9A-Za-z_.]+)\]")


def shown_ids(cover_dir, known=()):
    """Ids drawn in a marker tour; boot-pool logs carry the bare hex address, i.e. boot.<hex>."""
    shown = set()
    for p in sorted(Path(cover_dir).rglob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(d, dict):
            keys = d.keys()
        elif isinstance(d, list):
            keys = [x if isinstance(x, str) else x.get("text", "") for x in d]
        else:
            continue
        for s in keys:
            if not isinstance(s, str):
                continue
            for tag in TAG.findall(s):
                shown.add(tag)
                if f"boot.{tag}" in known:
                    shown.add(f"boot.{tag}")
    return shown


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cover")
    ap.add_argument("strings", nargs="?")
    ap.add_argument("--waive", default="docs/text_unshown.tsv")
    a = ap.parse_args()
    idx = batches.index()
    ids = {k: e for k, e in idx.items() if e.get("jp")}
    shown = shown_ids(a.cover, ids)
    waived = {}
    wp = ROOT / a.waive
    if wp.exists():
        for line in wp.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = re.split(r"\t| ", line, maxsplit=1)
            waived[parts[0]] = parts[1] if len(parts) > 1 else ""
    covered = 0
    missing = []
    for k, e in ids.items():
        if k in shown or e.get("id") in shown or k in waived or e.get("id") in waived:
            covered += 1
        else:
            missing.append(k)
    print(f"textcover: {len(ids)} strings, {covered} shown or waived, {len(missing)} unseen")
    for k in missing[:80]:
        print("  unseen", k)
    if missing:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
