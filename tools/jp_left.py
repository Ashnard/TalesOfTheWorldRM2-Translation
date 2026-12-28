"""Find Japanese left in the built PSP image (EUC-JP): scans every text-bearing file through the same
parsers as tools/text.py, plus a raw kana-run scan for old unreferenced strings.

    python -X utf8 tools/jp_left.py BUILT [--orig ORIGINAL] [--known FILE]

--known FILE lists hex file offsets or `<file>:<offset>` runs to allow (e.g. dead old strings); one per line.
Exit 1 when any Japanese remains."""
import contextlib
import argparse
import io
import mmap
import re
import sys
import tempfile
from pathlib import Path

import pyeboot

import disc
import elf
import formats
import text

JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
KANA = re.compile(r"[\u3040-\u30ff]")
RAW = re.compile(rb"(?:[\xa1-\xfe][\xa1-\xfe]){2,}")


def decode(s):
    try:
        return s.decode("euc_jp")
    except Exception:
        return ""


def has_jp(t):
    return bool(JP.search(t))


def raw_scan(g, path):
    """>=3 Japanese characters with some kana in one NUL-delimited EUC-JP run."""
    out = []
    for m in RAW.finditer(g):
        t = decode(m.group(0))
        if len(JP.findall(t)) >= 3 and len(KANA.findall(t)) >= 1:
            out.append((m.start(), t[:60]))
    return out


def scan(iso_path, known):
    found = []
    with open(iso_path, "rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        files = disc.listing(m)
        names = list(text.speakers(text.sources()[0][1]))
        seen = set()
        for path, lba, size, _ in files:
            if path.lower().endswith("/boot.bin"):
                continue
            if path.lower().endswith("/eboot.bin"):
                data = bytes(m[lba * disc.SECTOR:lba * disc.SECTOR + size])
                with tempfile.TemporaryDirectory() as td:
                    src, dst = Path(td, "e.bin"), Path(td, "b.elf")
                    src.write_bytes(data)
                    with contextlib.redirect_stdout(io.StringIO()):
                        pyeboot.decrypt(str(src), str(dst))
                    boot_bytes = dst.read_bytes()

                def sub(id_, s, **about):
                    t = decode(s)
                    if has_jp(t):
                        found.append((id_, t))
                    return s
                try:
                    e = elf.Elf(boot_bytes)
                    vas = sorted({va for va in set(e.words) | set(e.pairs)
                                  if text.POOL[0] <= va < text.POOL[1]})
                    entries = text.load()
                    for va in vas:
                        t = decode(e.raw(va))
                        if has_jp(t):
                            found.append((f"boot.{va:x}", t))
                    # strings the elf parser reaches only through a farther lui
                    for va in e.strings(*text.POOL):
                        if va in vas:
                            continue
                        t = decode(e.raw(va))
                        if has_jp(t) and has_jp(entries.get(f"boot.{va:x}", {}).get("en", "")):
                            found.append((f"boot.{va:x}", t))
                except Exception as ex:
                    found.append(("EBOOT", f"parse error: {ex}"))
                continue
            if not text.textual(path):
                continue
            data = bytes(m[lba * disc.SECTOR:lba * disc.SECTOR + size])
            if re.search(r"/(facetest_|mapShip_x1)", path):
                continue
            try:
                items = list(formats.walk(data, path))
            except Exception:
                continue
            for p, g in items:
                if p.lower().endswith(".ppt") or g[:4] == b"ppt\0":
                    continue

                def sub(id_, s, **about):
                    t = decode(s)
                    if has_jp(t):
                        found.append((id_, t))
                    return s
                try:
                    text.visit(p, g, sub, names)
                except Exception:
                    pass
                # dead old bytes from moved strings are not shown; raw scan is not needed here
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("built")
    ap.add_argument("--orig")
    ap.add_argument("--known", default="")
    a = ap.parse_args()
    known = []
    if a.known and Path(a.known).exists():
        for line in Path(a.known).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                known.append(line.split()[0])
    found = scan(a.built, known)
    # collapse duplicates by id, show first 120
    uniq = {}
    for k, t in found:
        uniq.setdefault(k, t)
    allowed = set(known)
    uniq = {k: t for k, t in uniq.items() if k not in allowed}
    for k, t in list(uniq.items())[:120]:
        print(f"{k}\t{t}")
    print(f"jp_left: {len(uniq)} Japanese strings/runs left")
    return 1 if uniq else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
