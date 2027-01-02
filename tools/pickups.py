"""Spanish item messages for ULJS00175. Addresses are relative to the loaded PRX."""
import struct


def relative(reg, delta):
    """Load a pointer relative to the JAL return address, independent of load base."""
    return [0x3C000000 | reg << 16 | ((delta + 0x8000) >> 16 & 0xffff),
            0x24000000 | reg << 21 | reg << 16 | (delta & 0xffff),
            0x03E00021 | reg << 16 | reg << 11]  # lui, addiu, addu reg,ra,reg


def insert(elf, new):
    # Reserve space alongside the battle format in the executable segment.
    # The normal allocator knows which holes are unused and updates HI/LO refs.
    battle, field = 0x422984, 0x4275A0
    if not (new.keys() & {battle, field}):
        return elf.replace(new)[0]  # preview with both messages still untranslated
    for va in (battle, field):
        fmt = new.get(va, b"")
        if fmt.count(b"%") != 1 or not fmt.endswith(b" %s.") or b"\n" in fmt:
            raise ValueError(f"expected a single Spanish item format at {va:#x}")
    data = new.copy()
    fallback = len(data[battle]) + 1
    data[battle] += b"\0Obtuviste un objeto.\0"
    code_offset = (len(data[battle]) + 3) & ~3
    reserve = 336
    data[battle] = data[battle].ljust(reserve, b"\0")
    image = bytearray(elf.replace(data)[0])

    def read(at):
        return struct.unpack_from("<I", image, elf.off(at))[0]

    def change(at, expected, value):
        if read(at) != expected:
            raise ValueError(f"unexpected pickup instruction at {at:#x}")
        struct.pack_into("<I", image, elf.off(at), value)

    def relocated(va, lo):
        # The allocator retains the LUI page; ADDIU sign-extends its low half.
        return ((va + 0x8000) & ~0xffff) + struct.unpack_from("<h", image, elf.off(lo))[0]

    found = relocated(battle, 0x8A57C)
    got = relocated(field, 0x177FD8)
    if image[elf.off(found):elf.off(found) + reserve] != data[battle]:
        raise ValueError("battle format allocation mismatch")
    if image[elf.off(got):elf.off(got) + len(data[field])] != data[field]:
        raise ValueError("field format allocation mismatch")
    cursor = found + code_offset

    def redirect(at, target, words):
        nonlocal cursor
        if cursor + len(words) * 4 > found + reserve:
            raise ValueError("pickup routines exceed reserved space")
        # Keep the original R_MIPS_26 relocation on the caller.
        change(at, 0x0C000000 | target >> 2, 0x0C000000 | cursor >> 2)
        for word in words:
            change(cursor, 0, word)
            cursor += 4

    # Battle: pass the existing name in a2 to the row's printf, keeping the
    # icon and item color. Skip construction of the old second (suffix) row.
    for at in (0x8A4BC, 0x8A660):  # first drop and subsequent drops
        ra = at + 8
        redirect(at, 0x25C978, [
            0x00A03021, *relative(5, found - ra), *relative(25, 0x25C978 - ra),
            0x03200008, 0])
    change(0x8A534, 0x2405000E, 0x10000029)  # b 0x8a5dc
    change(0x8A6B0, 0x8E630F10, 0x10000009)  # b 0x8a6d8

    # Field: the shared item dialog also handles failures. Only the exact
    # success pointer uses the single-line renderer, with a one-word va_list.
    ra = 0x1B1258
    redirect(ra - 8, 0x1B0FAC, [
        *relative(8, got - ra),
        0x10C80003, 0x27F9FD54,       # beq a2,t0,success; t9 = old renderer
        0x03200008, 0,                # jr t9; nop
        0x27BDFFE0, 0xAFBF001C,       # save ra
        *relative(25, 0x3CC48 - ra),
        0x0320F809, 0x00A02021,       # name = item_name(item)
        0x8FBF001C, 0xAFA20010,
        0x02002021, 0x27A50010,       # window (s0), &name
        0x02203021, 0x00003821,       # format (s1), no preceding width
        0x27F9FB10, 0x0320F809, 0,    # call 0x1b0d68
        0x8FBF001C, 0x27BD0020, 0x03E00008, 0])

    # Without an item object the original callers pass no usable argument.
    for at in (0x178090, 0x17D1A4):
        ra = at + 8
        redirect(at, 0x1B12D0, [
            *relative(8, got - ra), *relative(9, found + fallback - ra),
            0x00884026, 0x0128200A,  # xor t0,a0,t0; movz a0,t1,t0
            *relative(25, 0x1B12D0 - ra), 0x03200008, 0])
    return bytes(image)
