"""Take the whole disc apart and put it back together, with or without edits.

    python -X utf8 tools/disc.py identity [--out ISO]     no edits: the image must have the original's SHA-1

rebuild(path, data, edit) goes through nested gzip and EZBIND. edit(path, raw) gets every innermost file unpacked and
returns new bytes, or None to leave it. A gzip member whose contents did not change keeps its original compressed bytes:
the disc was packed with another deflate, so recompressing would change it."""
import argparse
import hashlib
import mmap
import struct
import sys
import zlib
from pathlib import Path

import formats as f

ROOT = Path(__file__).resolve().parents[1]
SECTOR = 2048
TABLE, TABLE_AT, TABLE_ROWS = "/PSP_GAME/USRDIR/module/libfile.prx", 644, 10806
UNLISTED = {"/PSP_GAME/SYSDIR/EBOOT.BIN", "/PSP_GAME/SYSDIR/BOOT.BIN", "/PSP_GAME/PARAM.SFO", "/PSP_GAME/ICON0.PNG",
            "/PSP_GAME/PIC1.PNG", "/PSP_GAME/USRDIR/browser.prx"}  # opened by the PSP itself


def original():
    """(path of the original image, its SHA-1), from rom.sha1."""
    sha, name = (ROOT / "rom.sha1").read_text(encoding="utf-8").split(None, 1)
    return ROOT / name.strip(), sha


def listing(m):
    """[(path, first sector, size, position of the directory record)] of an ISO9660 image, in disc order."""
    out, todo = [], [("", *struct.unpack_from("<I4xI", m, 16 * SECTOR + 158))]
    while todo:
        path, lba, size = todo.pop()
        base, i = lba * SECTOR, 0
        while i < size:
            n = m[base + i]
            if not n:
                i = (i // SECTOR + 1) * SECTOR
                continue
            name = bytes(m[base + i + 33:base + i + 33 + m[base + i + 32]])
            if name not in (b"\0", b"\1"):
                at, full = struct.unpack_from("<I4xI", m, base + i + 2), path + "/" + name.decode("latin1").split(";")[0]
                if m[base + i + 25] & 2:
                    todo.append((full, *at))
                else:
                    out.append((full, *at, base + i))
            i += n
    return sorted(out, key=lambda r: r[1])


def regzip(old, raw, *, mem_level=8):
    """raw as a gzip member with old's header (it holds the file name)."""
    p = 10
    if old[3] & 8:
        p = old.index(b"\0", p) + 1
    z = zlib.compressobj(9, zlib.DEFLATED, -15, mem_level)
    return old[:p] + z.compress(raw) + z.flush() + struct.pack("<II", zlib.crc32(raw), len(raw) & 0xFFFFFFFF)


def rebuild(path, b, edit=None, seen=None):
    """b taken apart to the innermost files and built again from the parts."""
    g = f.gunzip(b)
    if g[:6] == b"EZBIND":
        align, members = f.parse_ezbind(g)
        new = f.build_ezbind(align, [(n, rebuild(f"{path}/{n.decode('latin1')}", d, edit, seen)) for n, d in members])
        kind = "archive"
    elif g[:8] == b"FaceChat":
        head, strings = f.parse_scr(g)
        changed = edit and edit(path, g)
        new, kind = changed or f.build_scr(head, strings), "script"
    else:
        new, kind = (edit and edit(path, g)) or g, "file"
    if seen is not None:
        seen[kind] = seen.get(kind, 0) + 1
    if new == g:
        return bytes(b)
    return regzip(b, new) if g is not b else new


def packed(path):
    return "/USRDIR/" in path and path.endswith((".arc", ".bin"))


def file_table(b):
    """{(first sector, size): position} of libfile.prx: the game finds its files here, not in the disc's directory.
    { u32 hash of the name, u32 sector, u32 size } rows sorted by hash, for everything the game opens itself."""
    rows = {struct.unpack_from("<II", b, i): i for i in range(TABLE_AT + 4, TABLE_AT + 12 * TABLE_ROWS, 12)}
    assert len(rows) == TABLE_ROWS
    return rows


def image(m, new):
    """Yield the whole image in order. new: {path: bytes}; a file that outgrows its sectors moves to the end."""
    files, end, extra, recs = listing(m), len(m), [], {}
    assert end % SECTOR == 0
    if new:
        assert TABLE not in new
        at, size = next((lba * SECTOR, size) for path, lba, size, _ in files if path == TABLE)
        table = file_table(m[at:at + size])
    for path, lba, size, rec in files:
        if path in new:
            d, row = new[path], table.get((lba, size))
            assert row or path in UNLISTED, f"{path} is not in the game's file table"
            if -(-len(d) // SECTOR) > -(-size // SECTOR):
                lba = end // SECTOR
                extra.append(d)
                end += -(-len(d) // SECTOR) * SECTOR
            both = [struct.pack("<I", v) + struct.pack(">I", v) for v in (lba, len(d))]
            recs[rec + 2] = both[0] + both[1]
            if row:
                recs[at + row] = struct.pack("<II", lba, len(d))
    recs[16 * SECTOR + 80] = struct.pack("<I", end // SECTOR) + struct.pack(">I", end // SECTOR)

    def original_part(a, b):
        part = bytearray(m[a:b])
        for pos, d in recs.items():
            if a <= pos < b:
                part[pos - a:pos - a + len(d)] = d
        return bytes(part)

    pos = 0
    for path, lba, size, _ in files:
        at, room = lba * SECTOR, -(-size // SECTOR) * SECTOR
        if path not in new or at < pos:
            assert path not in new, f"{path} shares its sectors with another file"
            continue
        yield original_part(pos, at)
        d = new[path]
        if len(d) <= room:
            tail = m[at + len(d):at + room] if len(d) == size else b"\0" * (room - len(d))
            yield d + tail
        else:
            yield b"\0" * room
        pos = at + room
    yield original_part(pos, len(m))
    for d in extra:
        yield d.ljust(-(-len(d) // SECTOR) * SECTOR, b"\0")


def write(new, out):
    """Write the original image with {path: bytes} replaced; returns its SHA-1."""
    sha = hashlib.sha1()
    with open(original()[0], "rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        o = open(out, "wb") if out else None
        try:
            for part in image(m, new):
                sha.update(part)
                if o:
                    o.write(part)
        finally:
            if o:
                o.close()
    return sha.hexdigest()


def verify(iso):
    """The game's file table and the disc's directory name the same places."""
    with open(iso, "rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        files = {path: (lba, size) for path, lba, size, _ in listing(m)}
        lba, size = files[TABLE]
        rows = file_table(m[lba * SECTOR:lba * SECTOR + size])
        assert not rows.keys() - set(files.values()), "file table and directory differ"


def identity(out=None):
    """Every file rebuilt from its parts, the image written from them. Returns (ok, counts)."""
    iso, want = original()
    seen, new = {}, {}
    with open(iso, "rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        for path, lba, size, _ in listing(m):
            if packed(path):
                new[path] = rebuild(path, m[lba * SECTOR:lba * SECTOR + size], seen=seen)
    return write(new, out) == want, seen, len(new)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["identity"])
    ap.add_argument("--out")
    a = ap.parse_args()
    ok, seen, n = identity(a.out)
    print(f"{n} disc files rebuilt ({seen}): the image is {'byte-identical' if ok else 'DIFFERENT'}")
    sys.exit(not ok)


if __name__ == "__main__":
    main()
