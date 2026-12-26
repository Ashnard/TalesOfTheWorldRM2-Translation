"""Radiant Mythology 2 file formats: EZBIND archives, FaceChat scripts, quest tables. Layouts: docs/re/formats.md.

Every parse_x has a build_x, and build(parse(b)) == b on the original disc (tools/check.py proves it)."""
import struct
import zlib

ENC = "euc_jp"


def gunzip(b):
    """Contents of a gzip member; anything else comes back unchanged."""
    return zlib.decompressobj(31).decompress(b) if b[:3] == b"\x1f\x8b\x08" else b


def name_hash(name):
    """EZBIND lookup key: of the file NAME, not the data, so an edited member keeps it."""
    h = 0
    for c in name:
        h = (h * 37 + (c if c < 0x80 else c - 0x100)) & 0xFFFFFFFF  # signed char in the game's code
    return h


def _up(n, a):
    return (n + a - 1) // a * a


def parse_ezbind(b):
    """-> (align, [(name bytes, stored data)]). b may run past the archive's end (copies inside BOOT.BIN)."""
    assert b[:8] == b"EZBIND\0\0", b[:8]
    n, align = struct.unpack_from("<II", b, 8)
    out = []
    for i in range(n):
        no, size, off, h = struct.unpack_from("<4I", b, 16 + 16 * i)
        name = bytes(b[no:b.index(b"\0", no)])
        assert h == name_hash(name), (name, hex(h))
        out.append((name, bytes(b[off:off + size])))
    return align, out


def build_ezbind(align, members):
    names, name_at = b"", []
    for name, _ in members:
        name_at.append(16 + 16 * len(members) + len(names))
        names += name + b"\0"
    pos = _up(16 + 16 * len(members) + len(names), align)
    head, data = b"EZBIND\0\0" + struct.pack("<II", len(members), align), b""
    for (name, d), no in zip(members, name_at):
        head += struct.pack("<4I", no, len(d), pos + len(data), name_hash(name))
        data += d + b"\0" * (_up(len(d), align) - len(d))
    return (head + names).ljust(pos, b"\0") + data


def walk(b, path=""):
    """Yield (path, unpacked bytes) for every file inside nested gzip/EZBIND."""
    g = gunzip(b)
    if g[:6] == b"EZBIND":
        for name, d in parse_ezbind(g)[1]:
            yield from walk(d, f"{path}/{name.decode('latin1')}")
    else:
        yield path, g


def parse_scr(b):
    """FaceChat script -> (header and command bytes, [string bytes])."""
    assert b[:8] == b"FaceChat", b[:8]
    _, count, words, _ = struct.unpack_from("<4H", b, 8)
    table = 16 + words * 2
    base = table + 2 * count
    offs = struct.unpack_from(f"<{count}H", b, table)
    return b[:table], [b[base + o:b.index(b"\0", base + o)] for o in offs]


def build_scr(head, strings):
    assert struct.unpack_from("<H", head, 10)[0] == len(strings), "string count changed"
    offs, body = [], b""
    for s in strings:
        offs.append(len(body))
        body += s + b"\0"
    assert not offs or offs[-1] < 0x10000, "script text over 64 KB"
    return head + struct.pack(f"<{len(offs)}H", *offs) + body


def parse_idtable(b):
    """qsummary.bin and qtext 0000.bin: (u16 id, u32 offset) rows, an all-FF row, then text -> [(id, offset, bytes)]."""
    rows, i = [], 0
    while True:
        id_, off = struct.unpack_from("<HI", b, i)
        i += 6
        if off == 0xFFFFFFFF:
            return rows
        rows.append((id_, off, b[off:b.index(b"\0", off)]))
