"""RM2 Spanish wire encoding and matching PSP libfont tables."""
import struct
import unicodedata

LETTERS = "áéíóúüñÁÉÍÓÚÜÑ¿¡"
SLOTS = "АБВГДЕЁЖЗИЙКЛМНО"  # EUC-JP A7A1..A7B0
RETIRED = "∀∂∃∇∈∋√∝∠∧∨∩∪∫∬∴"
ADVANCE = dict(zip(LETTERS, (13, 13, 8, 13, 13, 13, 13, 16, 14, 8, 16, 15, 15, 15, 15, 7), strict=True))
TO_WIRE = str.maketrans(LETTERS, SLOTS)
FROM_WIRE = str.maketrans(SLOTS, LETTERS)
CONVERSION = 0x49CE78 + 0xC0


def encode(value):
    value = unicodedata.normalize("NFC", value)
    if set(value).intersection(SLOTS + RETIRED):
        raise ValueError("reserved Spanish font slot in text")
    data = value.translate(TO_WIRE).encode("euc_jp")
    if b"\x8f" in data:
        raise ValueError("three-byte EUC-JP is unsupported")
    return data


def decode(data, errors="strict"):
    return data.decode("euc_jp", errors).translate(FROM_WIRE)


def patch(image, start, count):
    """Patch a mutable ELF after the normal spacing fixes. Preserve sorted search order."""
    end = CONVERSION + 2 * len(SLOTS)
    if image[CONVERSION:end] != SLOTS.encode("utf-16le"):
        raise ValueError("unexpected RM2 conversion table")
    rows = list(struct.iter_unpack("<HBB", image[start:start + count * 4]))
    rows = [r for r in rows if chr(r[0]) not in RETIRED]
    rows.extend((ord(c), 0, w) for c, w in ADVANCE.items())
    if len(rows) != count or len({r[0] for r in rows}) != count:
        raise ValueError("unexpected RM2 width table")
    image[CONVERSION:end] = LETTERS.encode("utf-16le")
    for i, row in enumerate(sorted(rows)):
        struct.pack_into("<HBB", image, start + i * 4, *row)
    clamp_top(image)


def clamp_top(image):
    """Clip negative drawing coordinates to zero without shifting descenders."""
    # Two identical returns in the glyph renderer. Share the first epilogue
    # and use the spare instructions in the second for a signed Y clamp.
    def branch(pc, dest):
        return 0x10000000 | (((dest - pc - 4) // 4) & 0xffff)

    offset = 0xc0
    first, second, site = (offset + va for va in (0x25c708, 0x25c748, 0x25c6c0))
    if (image[first:first + 60] != image[second:second + 60] or
            struct.unpack_from("<II", image, site) != (0x24080400, 0x01024023)):
        raise ValueError("unexpected RM2 font renderer")
    stub = second + 8
    struct.pack_into("<II", image, second, branch(second, first), 0)
    struct.pack_into("<II", image, site, branch(site, stub), 0x24080400)  # li t0, 16 * 64
    struct.pack_into("<4I", image, stub,
                     0x01024023,  # subu t0,t0,v0 (baseline minus bearing)
                     0x29090000,  # slti t1,t0,0
                     branch(stub + 8, site + 8),
                     0x0009400B)  # movn t0,zero,t1 (delay slot)
