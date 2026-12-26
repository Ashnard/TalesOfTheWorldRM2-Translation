"""Build the patched disc image from script/.

    python -X utf8 tools/build.py [--out build/tow_rm2_en.iso]     English where there is some, else the Japanese
    python -X utf8 tools/build.py --marker [--out build/marker.iso]   every line shows its id and filler text

Only what changed is packed again. The executable goes in signed (EBOOT.BIN); BOOT.BIN, the developers' plain copy that
the PSP never runs, stays as it is."""
import argparse
import mmap
import re
import sys
import tempfile
from pathlib import Path

import pyeboot

import check_rom
import disc
import text

ROOT = Path(__file__).resolve().parents[1]
EBOOT = "/PSP_GAME/SYSDIR/EBOOT.BIN"
KEEP = re.compile(r"%[-+ 0#]*\d*(?:\.\d+)?[a-zA-Z%]|\$M|○○")  # filled in by the game: a marker keeps them, in order
FILLER = "The quick brown fox jumps over the lazy dog. " * 40


def marker(e):
    """[id] and filler: as many lines as the Japanese, each a quarter longer in bytes, what the game fills in kept."""
    tag = e["id"].replace("boot.", "")
    if e["box"] == "label":  # little room: see text.labels
        return f"[{tag[6:9]}]"
    if "bytes" in e:
        return ("[" + tag)[:e["bytes"]] if not KEEP.search(e["jp"]) else None
    out = []
    for i, line in enumerate(e["jp"].split("\n")):
        codes = "".join(KEEP.findall(line))
        head = f"[{tag}]" if i == 0 else f"[{i + 1}]"
        out.append(f"{head}{codes} {FILLER}"[:max(len(head) + len(codes), len(line) * 5 // 2)].rstrip() if line else "")
    return "\n".join(out)


def sign(plain):
    with tempfile.TemporaryDirectory() as d:
        src, dst = Path(d, "boot.elf"), Path(d, "eboot.bin")
        src.write_bytes(plain)
        pyeboot.sign(str(src), str(dst), "1")
        pyeboot.decrypt(str(dst), str(src))
        assert src.read_bytes()[:len(plain)] == plain, "the signed executable does not decrypt to what went in"
        return dst.read_bytes()


def changed_files(sub):
    """{disc path: new bytes} for every file sub changes."""
    new = {}
    with open(disc.original()[0], "rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        for path, lba, size, _ in disc.listing(m):
            if path != text.BOOT and not text.textual(path):
                continue
            b = m[lba * disc.SECTOR:lba * disc.SECTOR + size]
            if path == text.BOOT:
                n = text.executable(b, "boot", sub)
                if n != b:
                    new[EBOOT] = sign(n)
            else:
                n = disc.rebuild(path, b, lambda p, g: text.visit(p, g, sub))
                if n != b:
                    new[path] = n
    return new


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--marker", action="store_true")
    ap.add_argument("--only", default="", help="regular expression on ids, to find the entry that breaks a build")
    ap.add_argument("--out")
    a = ap.parse_args()
    check_rom.check()
    entries = {i: e for i, e in text.load().items() if re.match(a.only, i)}
    sub = text.Insert(entries, marker) if a.marker else text.Insert(entries)
    new = changed_files(sub)
    want = {i for i, e in entries.items() if (marker(e) if a.marker else e["en"])}
    if want - sub.used:
        sys.exit(f"{len(want - sub.used)} entries found no place: {sorted(want - sub.used)[:5]}")
    out = Path(a.out or ROOT / "build" / ("marker.iso" if a.marker else "tow_rm2_en.iso"))
    out.parent.mkdir(exist_ok=True)
    sha = disc.write(new, out)
    print(f"{out}: {len(sub.used)} strings in {len(new)} files, {out.stat().st_size} bytes, sha1 {sha}")


if __name__ == "__main__":
    main()
