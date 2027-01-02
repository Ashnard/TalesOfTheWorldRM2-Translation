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
import spanish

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


def patch(b, *, es=False):
    """Letter spacing: the game makes no character narrower than 8 units, so i and l (3) stand apart. 6 looks right;
    the two spaces, 0 in the width table, keep the 8 they had. tools/fit.py counts the same way.
    The class list's name column is 60 px wide (fits the Japanese name, cuts "Swordsman"); widen it to 80 px, still
    well short of the Level column."""
    b = bytearray(b)
    for at, old, new in ((0x258900, 0x24020008, 0x24020006), (0x258904, 0x28830008, 0x28830006),
                         (0x258930, 0x24020008, 0x24020006), (0x258938, 0x28830008, 0x28830006),
                         (0x2589AC, 0x28830008, 0x28830006), (0x2589B0, 0x24020008, 0x24020006),
                         (0x18E2FC, 0x2405003C, 0x24050050),
                         (fit.WIDTHS_AT, 0x00000020, 0x08000020), (0x4A8E14,0x00003000, 0x08003000)):
        assert struct.unpack_from("<I", b, at + 0xC0)[0] == old, hex(at)
        struct.pack_into("<I", b, at + 0xC0, new)
    if es:
        spanish.patch(b, fit.WIDTHS_AT + 0xC0, fit.WIDTHS)
    return bytes(b)


def changed_files(sub, *, movies=True, graphics=True, es=False, pickup_formats=False):
    """{disc path: new bytes} for every file sub changes."""
    new = {}
    with open(disc.original()[0], "rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        for path, lba, size, _ in disc.listing(m):
            movie = pmf_sub.movie_name(path)
            if path != text.BOOT and not text.textual(path) and not gfx.has_archive(path) and not movie:
                continue
            b = m[lba * disc.SECTOR:lba * disc.SECTOR + size]
            if path == text.BOOT:
                boot = text.executable(b, "boot", sub, pickup_formats=pickup_formats)
                new[EBOOT] = sign(patch(gfx.patch_boot(boot) if graphics else boot, es=es))
            elif movie:
                if not movies:
                    continue
                n = pmf_sub.build(movie).read_bytes()
                if n != bytes(b):
                    new[path] = n
            else:
                n = disc.rebuild(path, b, lambda p, g: text.visit(p, g, sub) or (gfx.visit(p, g) if graphics else None))
                if n != b:
                    new[path] = n
    return new


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--marker", action="store_true")
    ap.add_argument("--original-movies", action="store_true",
                    help="keep all original PMFs for hardware comparisons, without movie subtitles")
    ap.add_argument("--only", default="", help="regular expression on ids, to find the entry that breaks a build")
    ap.add_argument("--out")
    ap.add_argument("--version", help="label the XMB icon with the language and this patch version")
    ap.add_argument("--lang", choices=["en", "es-419"], default="en")
    ap.add_argument("--preview", action="store_true", help="incomplete Spanish with original Japanese assets")
    ap.add_argument("--media-preview", action="store_true", help="incomplete Spanish with localized graphics and movies")
    ap.add_argument("--font-probe", action="store_true", help="Spanish font test ISO, original movies")
    a = ap.parse_args()
    if a.media_preview:
        if a.preview or a.lang != "es-419":
            ap.error("--media-preview requires --lang es-419 without --preview")
        a.preview = True
    check_rom.check()
    entries = {i: e for i, e in text.load().items() if re.match(a.only, i)}
    sub = text.Insert(entries, marker) if a.marker else text.Insert(entries, lambda e: fit.guide_layout(e, e["en"] or None))
    if a.font_probe:
        if a.marker or a.only:
            ap.error("font probe requires the complete non-marker catalog")
        for key, line in {"42ac88": spanish.LETTERS, "42273c": spanish.LETTERS,
                          "42abb8": "¿Qué?", "42abc0": "¡Ánimo!", "42abc8": "Pingüino"}.items():
            entries["boot." + key]["en"] = line
        a.out = a.out or ROOT / "build/font_es419.iso"
    es = a.lang == "es-419"
    if not es and a.out and Path(a.out).stem.endswith("_es419"):
        ap.error("Spanish output paths require --lang es-419")
    if a.preview and not es:
        ap.error("--preview requires --lang es-419")
    if es:
        if a.font_probe or a.only or a.out or (a.marker and a.preview) or (a.original_movies and (a.marker or a.preview)):
            ap.error("Spanish uses dedicated output paths. Choose marker, preview or complete.")
        import es419
        try:
            data = es419.catalog()
        except ValueError as exc:
            ap.error(str(exc))
        if a.marker:
            a.out = ROOT / "build/marker_es419.iso"
        else:
            lines = es419.validate(data, complete=not a.preview)
            # None preserves original bytes, including explicitly retained text.
            sub = text.Insert(entries, lambda e: fit.guide_layout(e, lines.get(e["id"])))
            a.out = ROOT / "build" / ("preview_es419.iso" if a.preview else "tow_rm2_es419.iso")
            if a.media_preview:
                a.out = ROOT / "build/media_preview_es419.iso"
            if a.original_movies:
                a.out = ROOT / "build/tow_rm2_es419_original_movies.iso"
            if not a.preview or a.media_preview:
                es419.media()
    original_media = es and ((a.preview and not a.media_preview) or a.marker)
    new = changed_files(sub, movies=not (a.font_probe or original_media or a.original_movies),
                        graphics=not original_media, es=es or a.font_probe, pickup_formats=es and not a.marker)
    want = {i for i, e in entries.items() if (marker(e) if a.marker else e["en"])}
    if es and not a.marker:
        want = set(lines)
    if want - sub.used:
        sys.exit(f"{len(want - sub.used)} entries found no place: {sorted(want - sub.used)[:5]}")
    name = "tow_rm2_en_original_movies.iso" if a.original_movies else "tow_rm2_en.iso"
    out = Path(a.out or ROOT / "build" / ("marker.iso" if a.marker else name))
    out.parent.mkdir(exist_ok=True)
    if a.version is not None:
        new[xmb.ICON] = xmb.labeled_icon(gfx.iso_bytes(xmb.ICON), a.lang, a.version)
    sha = disc.write(new, out)
    disc.verify(out)
    print(f"{out}: {len(sub.used)} strings in {len(new)} files, {out.stat().st_size} bytes, sha1 {sha}")


if __name__ == "__main__":
    main()
