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
    patch_menus(image)
    # Save location and party names overwrite a fixed number of bytes of
    # padding. Odd-length names can split a two-byte space and break the
    # PSP's UTF-8 reader. Keep the separate numeric padding cell two bytes.
    for va, size in ((0x41E5F8, 20), (0x41E654, 12)):
        at = va + 0xC0
        if image[at:at + size] != b"\xa1\xa1" * (size // 2):
            raise ValueError(f"unexpected save padding at {va:#x}")
        image[at:at + size] = b" " * size


def patch_menus(b):
    # Dungeon exit confirmations and gathering tool lists each have two
    # constructors. Both center from the measured width.
    for at in (0x16C548, 0x16DDC8, 0x177D60, 0x17D90C):
        assert struct.unpack_from("<I", b, at + 0xC0)[0] == 0x24050080, hex(at)
        struct.pack_into("<I", b, at + 0xC0, 0x240500A0)  # 128 -> 160 px
    # Both crafting header constructors. Widen the frame and background
    # together, move the title beside the square and shift the skill block.
    for base in (0x1B2DB8, 0x1B3010):
        for offset, old, new in (
            (0, 296, 336), (0x2C, 296, 336),
            (0xE0, 48, 28), (0x104, 108, 142),
            # Keep the rank clear of the three-digit skill counter at (100).
            (0x124, 140, 172), (0x154, 212, 244), (0x19C, 226, 266),
        ):
            at = base + offset + 0xC0
            if struct.unpack_from("<I", b, at)[0] != 0x24050000 + old:
                raise ValueError(f"unexpected RM2 crafting instruction at {at:#x}")
            struct.pack_into("<I", b, at, 0x24050000 + new)
    # Inventory: match the 10px count and its baseline, and allow 6px
    # more space before it. Artes: 11px in both the list and assigned slots.
    # Status: use 10px for all three columns and allow for 100.00.
    for at, old, new in ((0x1BDA5C, 0x2405000C, 0x2405000A), (0x1BDBF4, 0x2405000C, 0x2405000A),
                         (0x1BDA6C, 0x24060003, 0x24060004), (0x1BDC04, 0x24060003, 0x24060004),
                         (0x1BD3F0, 0x2625FFE0, 0x2625FFE6),
                         (0x1D48A8, 0x2405000C, 0x2405000B), (0x1D49C4, 0x2405000C, 0x2405000B),
                         (0x1D48B8, 0x24060002, 0x24060003), (0x1D49D4, 0x24060002, 0x24060003),
                         (0x1D5118, 0x2405000C, 0x2405000B), (0x1D5254, 0x2405000C, 0x2405000B),
                         (0x1C9278, 0x24050016, 0x24050021), (0x1C9544, 0x24050016, 0x24050021),
                         (0x1C91C4, 0x2405000C, 0x2405000A), (0x1C9490, 0x2405000C, 0x2405000A),
                         (0x1C9264, 0x2405000C, 0x2405000A), (0x1C9530, 0x2405000C, 0x2405000A),
                         (0x1C9308, 0x2405000C, 0x2405000A), (0x1C95D4, 0x2405000C, 0x2405000A)):
        if struct.unpack_from("<I", b, at + 0xC0)[0] != old:
            raise ValueError(f"unexpected RM2 menu instruction at {at:#x}")
        struct.pack_into("<I", b, at + 0xC0, new)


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
