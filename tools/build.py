"""Build the patched disc image from script/.

    python -X utf8 tools/build.py [--out build/tow_rm2_en.iso]     English where there is some, else the Japanese
    python -X utf8 tools/build.py --marker [--out build/marker.iso]   every line shows its id and filler text

Only what changed is packed again. The executable goes in signed (EBOOT.BIN); BOOT.BIN, the developers' plain copy that
the PSP never runs, stays as it is."""
import argparse
import mmap
import re
import struct
import sys
import tempfile
from pathlib import Path

import pyeboot

import check_rom
import disc
import fit
import gfx
import pmf_sub
import xmb
import text

ROOT = Path(__file__).resolve().parents[1]
EBOOT = "/PSP_GAME/SYSDIR/EBOOT.BIN"
KEEP = re.compile(r"%[-+ 0#]*\d*(?:\.\d+)?[a-zA-Z%]|\$[A-Za-z]|○○")  # filled in by the game; markers keep them
FILLER = "The quick brown fox jumps over the lazy dog. " * 40


def marker(e):
    """[id] and filler: as many lines as the Japanese, each a quarter longer in bytes, what the game fills in kept."""
    tag = e["id"].replace("boot.", "")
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


def patch(b):
    """Letter spacing: the game makes no character narrower than 8 units, so i and l (3) stand apart. 6 looks right;
    the two spaces, 0 in the width table, keep the 8 they had. tools/fit.py counts the same way.
    The class list's name column is 60 px wide (fits the Japanese name, cuts "Swordsman"); widen it to 80 px, still
    well short of the Level column."""
    b = bytearray(b)
    # Dungeon exit confirmations and gathering tool lists each have two
    # constructors. Both center from the measured width. Leave room for
    # the question mark and the last glyph of "Copper Mattock".
    for at in (0x16C548, 0x16DDC8, 0x177D60, 0x17D90C):
        assert struct.unpack_from("<I", b, at + 0xC0)[0] == 0x24050080, hex(at)
        struct.pack_into("<I", b, at + 0xC0, 0x240500A0)  # 128 -> 160 px
    # Both crafting header constructors. Widen the frame and background
    # together, move the title beside the square and shift the skill block.
    for base in (0x1B2DB8, 0x1B3010):
        for offset, old, new in (
            (0, 296, 336), (0x2C, 296, 336),
            (0xE0, 48, 28), (0x104, 108, 150),
            (0x124, 140, 180), (0x154, 212, 252), (0x19C, 226, 266),
        ):
            at = base + offset + 0xC0
            assert struct.unpack_from("<I", b, at)[0] == 0x24050000 + old, hex(at)
            struct.pack_into("<I", b, at, 0x24050000 + new)
    # Inventory: match the 10px count and its baseline, and allow 6px
    # more space before it. Artes: 11px in both the list and assigned slots.
    # Status: move the Skill column right 14px to fit 100.00 beside Armoring.
    for at, old, new in ((0x1BDA5C, 0x2405000C, 0x2405000A), (0x1BDBF4, 0x2405000C, 0x2405000A),
                         (0x1BDA6C, 0x24060003, 0x24060004), (0x1BDC04, 0x24060003, 0x24060004),
                         (0x1BD3F0, 0x2625FFE0, 0x2625FFE6),
                         (0x1D48A8, 0x2405000C, 0x2405000B), (0x1D49C4, 0x2405000C, 0x2405000B),
                         (0x1D48B8, 0x24060002, 0x24060003), (0x1D49D4, 0x24060002, 0x24060003),
                         (0x1D5118, 0x2405000C, 0x2405000B), (0x1D5254, 0x2405000C, 0x2405000B),
                         (0x1C9278, 0x24050016, 0x24050024), (0x1C9544, 0x24050016, 0x24050024),
                         (0x258900, 0x24020008, 0x24020006), (0x258904, 0x28830008, 0x28830006),
                         (0x258930, 0x24020008, 0x24020006), (0x258938, 0x28830008, 0x28830006),
                         (0x2589AC, 0x28830008, 0x28830006), (0x2589B0, 0x24020008, 0x24020006),
                         (0x18E2FC, 0x2405003C, 0x24050050),
                         (fit.WIDTHS_AT, 0x00000020, 0x08000020), (0x4A8E14,0x00003000, 0x08003000)):
        assert struct.unpack_from("<I", b, at + 0xC0)[0] == old, hex(at)
        struct.pack_into("<I", b, at + 0xC0, new)
    return bytes(b)


def changed_files(sub, original_movies=False):
    """{disc path: new bytes} for every file sub changes."""
    new = {}
    with open(disc.original()[0], "rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        for path, lba, size, _ in disc.listing(m):
            movie = pmf_sub.movie_name(path)
            if movie and original_movies:
                continue
            if path != text.BOOT and not text.textual(path) and not gfx.has_archive(path) and not movie:
                continue
            b = m[lba * disc.SECTOR:lba * disc.SECTOR + size]
            if path == text.BOOT:
                new[EBOOT] = sign(patch(gfx.patch_boot(text.executable(b, "boot", sub))))
            elif movie:
                n = pmf_sub.build(movie).read_bytes()
                if n != bytes(b):
                    new[path] = n
            else:
                n = disc.rebuild(path, b, lambda p, g: text.visit(p, g, sub) or gfx.visit(p, g))
                if n != b:
                    new[path] = n
    return new


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--marker", action="store_true")
    ap.add_argument("--original-movies", action="store_true",
                    help="keep all original PMFs for hardware comparisons, without English movie subtitles")
    ap.add_argument("--only", default="", help="regular expression on ids, to find the entry that breaks a build")
    ap.add_argument("--out")
    ap.add_argument("--version", help="label the XMB icon with the language and this patch version")
    a = ap.parse_args()
    check_rom.check()
    entries = {i: e for i, e in text.load().items() if re.match(a.only, i)}
    sub = text.Insert(entries, marker) if a.marker else text.Insert(entries, lambda e: fit.guide_layout(e, e["en"] or None))
    new = changed_files(sub, a.original_movies)
    want = {i for i, e in entries.items() if (marker(e) if a.marker else e["en"])}
    if want - sub.used:
        sys.exit(f"{len(want - sub.used)} entries found no place: {sorted(want - sub.used)[:5]}")
    name = "tow_rm2_en_original_movies.iso" if a.original_movies else "tow_rm2_en.iso"
    out = Path(a.out or ROOT / "build" / ("marker.iso" if a.marker else name))
    out.parent.mkdir(exist_ok=True)
    if a.version is not None:
        new[xmb.ICON] = xmb.labeled_icon(gfx.iso_bytes(xmb.ICON), "en", a.version)
    sha = disc.write(new, out)
    disc.verify(out)
    print(f"{out}: {len(sub.used)} strings in {len(new)} files, {out.stat().st_size} bytes, sha1 {sha}")


if __name__ == "__main__":
    main()
