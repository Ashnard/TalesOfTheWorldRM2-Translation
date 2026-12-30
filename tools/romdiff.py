"""Diff the built disc against the original, allowing writes only in text/graphics/movie files and disc metadata.

    python -X utf8 tools/romdiff.py [ORIG] [BUILT]

Allowed sectors: EBOOT.BIN, ICON0.PNG, textual files, redrawn texture archives and the six subtitle PMFs (in either image),
plus ISO9660 PVD/directory sectors and the file table listing moved files. Exit 1 on a differing sector outside
those ranges.
"""
import argparse
import mmap
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import disc
import gfx
import pmf_sub
import text
import xmb

SECTOR = disc.SECTOR


def editable(path):
    p = path.replace("\\", "/")
    return (p == xmb.ICON or p.lower() == "/psp_game/sysdir/eboot.bin" or text.textual(p)
            or gfx.has_archive(p) or bool(pmf_sub.movie_name(p)))


def mark(m, allowed):
    def sectors(lo, hi):
        for s in range(lo // SECTOR, (hi + SECTOR - 1) // SECTOR):
            if s < len(allowed):
                allowed[s] = 1

    def add(lo, hi):
        sectors(lo, min(hi, len(m)))

    # PVD and directory records are metadata the build updates (records live inside directory sectors)
    add(16 * SECTOR, 17 * SECTOR)
    for path, lba, size, rec in disc.listing(m):
        add(rec, rec + 35)
        if path == disc.TABLE or editable(path):
            add(lba * SECTOR, lba * SECTOR + -(-size // SECTOR) * SECTOR)


def check_movies(orig, new):
    """Allow only indexed AVC payload and matching PSP index changes."""
    def locations(image):
        return {p: (lba * SECTOR, size) for p, lba, size, _ in disc.listing(image)
                if p.lower().endswith(".pmf")}

    files = locations(orig)
    if locations(new) != files:
        sys.exit("PMF files moved or resized")
    changed = frames = 0
    for path, (start, size) in files.items():
        expected = bytearray(orig[start:start+size])
        actual = new[start:start+size]
        if actual == expected:
            continue
        if not pmf_sub.movie_name(path):
            sys.exit(f"{path}: unexpected movie edit")
        slots, tables, stamps = pmf_sub.layout(expected)
        for _, a, b in slots:
            expected[a:b] = actual[a:b]
        video = b"".join(actual[a:b] for _, a, b in slots)
        pmf_sub.index_video(expected, slots, tables, stamps, video)
        if actual != expected:
            sys.exit(f"{path}: stale PSP frame index or changed non-video data")
        changed += 1
        frames += sum(count for _, _, count in tables)
    print(f"movies: {len(files)-changed} original, {changed} replaced, {frames} frames indexed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("orig", nargs="?", default=str(disc.original()[0]))
    ap.add_argument("built", nargs="?", default=str(ROOT / "build/tow_rm2_en.iso"))
    a = ap.parse_args()
    with open(a.orig, "rb") as fo, open(a.built, "rb") as fn:
        orig = mmap.mmap(fo.fileno(), 0, access=mmap.ACCESS_READ)
        new = mmap.mmap(fn.fileno(), 0, access=mmap.ACCESS_READ)
        check_movies(orig, new)
        nsec = (max(len(orig), len(new)) + SECTOR - 1) // SECTOR
        allowed = bytearray(nsec)
        mark(orig, allowed)
        mark(new, allowed)
        bad, diffs = [], 0
        for s in range(nsec):
            off = s * SECTOR
            a_b = orig[off:off + SECTOR]
            b_b = new[off:off + SECTOR]
            if a_b == b_b:
                continue
            if allowed[s]:
                diffs += 1
            elif len(bad) < 50:
                bad.append(off)
        if bad:
            for off in bad:
                print(f"0x{off:06X}: differing sector is outside allowed ranges")
            print(f"{len(bad)} bad sector(s); rejected")
            sys.exit(1)
    print(f"romdiff: {len(new)} bytes, {diffs} differing sectors inside allowed text/gfx/movie/metadata ranges")


if __name__ == "__main__":
    main()
