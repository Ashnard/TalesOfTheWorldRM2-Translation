"""One-command check (the pre-commit hook runs this): the original disc survives unpack -> repack byte for byte.

    python -X utf8 tools/check.py        exit 1 on any mismatch"""
import mmap
import struct
import sys
from pathlib import Path

import check_rom
import formats as f

ROOT = Path(__file__).resolve().parents[1]
SECTOR = 2048


def disc_files(m):
    """Yield (path, bytes) for every file in an ISO9660 image."""
    root = m[16 * SECTOR + 156:16 * SECTOR + 190]
    todo = [("", *struct.unpack_from("<I4xI", root, 2))]
    while todo:
        path, lba, size = todo.pop()
        d, i = m[lba * SECTOR:lba * SECTOR + size], 0
        while i < size:
            n = d[i]
            if not n:
                i = (i // SECTOR + 1) * SECTOR
                continue
            name = d[i + 33:i + 33 + d[i + 32]]
            if name not in (b"\0", b"\1"):
                at = struct.unpack_from("<I4xI", d, i + 2)
                full = path + "/" + name.decode("latin1").split(";")[0]
                if d[i + 25] & 2:
                    todo.append((full, *at))
                else:
                    yield full, m[at[0] * SECTOR:at[0] * SECTOR + at[1]]
            i += n


def main():
    check_rom.check()
    iso = ROOT / (ROOT / "rom.sha1").read_text(encoding="utf-8").split(None, 1)[1].strip()
    bad, arcs, scripts, strings, tables = [], 0, 0, 0, 0

    def archive(path, b):
        nonlocal arcs, scripts, strings, tables
        g = f.gunzip(b)
        if g[:6] == b"EZBIND":
            align, members = f.parse_ezbind(g)
            arcs += 1
            if f.build_ezbind(align, members) != g:
                bad.append(path)
            for name, d in members:
                archive(f"{path}/{name.decode('latin1')}", d)
        elif g[:8] == b"FaceChat":
            head, ss = f.parse_scr(g)
            scripts += 1
            strings += len(ss)
            if f.build_scr(head, ss) != g or any(s.decode(f.ENC).encode(f.ENC) != s for s in ss):
                bad.append(path)
        elif path.endswith(("qsummary.bin", "qtext.arc/0000.bin")):
            tables += len(f.parse_idtable(g))

    with open(iso, "rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        for path, b in disc_files(m):
            if path.endswith((".arc", ".bin")) and "/USRDIR/" in path:
                archive(path, b)
    print(f"{arcs} archives, {scripts} scripts ({strings} strings), {tables} quest rows; {len(bad)} mismatches")
    for p in bad[:20]:
        print("  MISMATCH", p)
    if bad or scripts != 1653:
        sys.exit(1)


if __name__ == "__main__":
    main()
