"""One-command check (the pre-commit hook runs this).

    python -X utf8 tools/check.py        exit 1 on any mismatch

- identity: the original disc taken apart to the innermost files and rebuilt has the original's SHA-1
- encoding: every script string survives decode -> encode
- quest tables parse"""
import mmap
import sys

import check_rom
import disc
import formats as f


def contents(seen):
    """Encoding and quest tables. Returns the paths that fail."""
    bad = []
    with open(disc.original()[0], "rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        for path, lba, size, _ in disc.listing(m):
            if not disc.packed(path):
                continue
            for p, g in f.walk(m[lba * disc.SECTOR:lba * disc.SECTOR + size], path):
                if g[:8] == b"FaceChat":
                    ss = f.parse_scr(g)[1]
                    seen["strings"] = seen.get("strings", 0) + len(ss)
                    if any(s.decode(f.ENC).encode(f.ENC) != s for s in ss):
                        bad.append(p)
                elif p.endswith(("qsummary.bin", "qtext.arc/0000.bin")):
                    seen["quest rows"] = seen.get("quest rows", 0) + len(f.parse_idtable(g))
    return bad


def main():
    check_rom.check()
    ok, seen, _ = disc.identity()
    bad = contents(seen)
    print(f"identity {'ok' if ok else 'FAILED'}; {seen}; {len(bad)} strings files that do not re-encode {bad[:5]}")
    if not ok or bad or seen["script"] != 1653:
        sys.exit(1)


if __name__ == "__main__":
    main()
