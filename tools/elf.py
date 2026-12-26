"""Strings in the game's relocatable executables (BOOT.BIN and the .prx modules): find them, move them.

The relocation table names every address in the file, so references are exact. A string is reached by pointers in tables
(R_MIPS_32) or by code (a lui/addiu pair). How each kind moves:
- pointer only: anywhere, also into new space after the module's zeroed memory;
- code: only within its 64 KB page, so that just the low half changes. Compilers share one lui between several strings.
  In the small modules the new space is in the same page.
- copied inline by code (lwl/lwr/lbu on the string): stays, and may not grow.
A string used by code never gives its old place away: a reference this module missed would then show Japanese, not junk."""
import bisect
import re
import struct
from collections import defaultdict

TEXT = re.compile(rb"(?:[\x20-\x7e\r\n\t]|[\xa1-\xa8\xb0-\xf4][\xa1-\xfe])+")
R32, HI16, LO16, ADDIU = 2, 5, 6, 9
WINDOW = 0x3000  # farthest lui seen before its low half


def page(va):
    return (va + 0x8000) >> 16


class Elf:
    def __init__(self, b):
        self.b = bytes(b)
        at, n = struct.unpack_from("<I", b, 28)[0], struct.unpack_from("<H", b, 44)[0]
        self.ph_at = [at + 32 * i for i in range(n)]
        self.ph = [struct.unpack_from("<8I", b, p) for p in self.ph_at]
        self.segs = [p for p in self.ph if p[0] == 1]  # type, offset, vaddr, paddr, filesz, memsz, flags, align
        self.words, self.pairs = defaultdict(list), defaultdict(list)
        self._relocations()

    def off(self, va):
        for _, o, v, _, size, *_ in self.segs:
            if v <= va < v + size:
                return o + va - v

    def u32(self, va):
        return struct.unpack_from("<I", self.b, self.off(va))[0]

    def raw(self, va):
        o = self.off(va)
        return self.b[o:self.b.index(b"\0", o)]

    def _relocations(self):
        base = [s[2] for s in self.segs]
        hi, lo = {}, []
        for typ, o, _, _, size, *_ in self.ph:
            if typ != 0x700000A0:
                continue
            for i in range(o, o + size, 8):
                at, info = struct.unpack_from("<II", self.b, i)
                va, ab = base[info >> 8 & 255] + at, info >> 16 & 255
                if info & 255 == R32:
                    self.words[base[ab] + self.u32(va)].append(va)
                elif info & 255 == HI16:
                    hi[va] = ab
                elif info & 255 == LO16:
                    lo.append((va, ab))
        order, self._farther = sorted(hi), defaultdict(list)
        for va, ab in lo:
            w = self.u32(va)
            low, found = (w & 0x7FFF) - (w & 0x8000), []
            for k in range(bisect.bisect_left(order, va) - 1, -1, -1):
                h = order[k]
                if va - h > WINDOW:
                    break
                if hi[h] == ab and self.u32(h) >> 16 & 31 == w >> 21 & 31:
                    found.append((base[ab] + ((self.u32(h) & 0xFFFF) << 16) + low) & 0xFFFFFFFF)
            for t in found[:1]:
                self.pairs[t].append(va)
            for t in set(found[1:]) - set(found[:1]):
                self._farther[t].append(va)

    def strings(self, first=0, last=1 << 32):
        """[va] of every referenced string with Japanese in it. A string no nearest lui reaches takes a farther one's
        low half: three sit in a branch's delay slot, with another branch's code between."""
        out = []
        for va in sorted(set(self.words) | set(self.pairs) | set(self._farther)):
            o = self.off(va) if first <= va < last else None
            if o is None:
                continue
            s = self.raw(va)
            if va % 4 or self.b[o - 1] or not TEXT.fullmatch(s) or all(c < 0x80 for c in s):
                continue
            if va not in self.words and va not in self.pairs:
                self.pairs[va] = self._farther[va]
            out.append(va)
        return out

    def fixed(self, va):
        """True when code copies the string inline instead of passing its address."""
        return any(self.u32(p) >> 26 != ADDIU for p in self.pairs.get(va, ()))

    def slot(self, va):
        """Bytes the string may use where it is, its end mark and the padding to the next 4 included."""
        return (len(self.raw(va)) + 4) // 4 * 4

    def replace(self, new):
        """{va: new bytes} written in; returns (the new file, bytes of new space used)."""
        b = bytearray(self.b)
        free, move = [], []
        for va, s in new.items():
            room = self.slot(va)
            if len(s) < room:
                b[self.off(va):self.off(va) + room] = s.ljust(room, b"\0")
            elif self.fixed(va):
                raise ValueError(f"{va:#x} is copied by code: at most {len(self.raw(va))} bytes, not {len(s)}")
            else:
                move.append(va)
                if va not in self.pairs:
                    free.append([va, room])
        # neighbouring free places join up
        holes = []
        for va, room in sorted(free):
            if holes and sum(holes[-1]) == va:
                holes[-1][1] += room
            else:
                holes.append([va, room])
        for va, room in holes:
            b[self.off(va):self.off(va) + room] = bytes(room)
        tail_at = -(-max(v + mem for _, _, v, _, _, mem, *_ in self.segs) // 16) * 16
        tail, put = bytearray(), {}

        def place(size, want=None):
            for h in holes:
                if h[1] >= size and (want is None or page(h[0]) == want == page(h[0] + size)):
                    at = h[0]
                    h[0], h[1] = h[0] + size, h[1] - size
                    return at

        for va in sorted(move, key=lambda v: (v not in self.pairs, -len(new[v]))):  # code's strings choose first
            s = new[va]
            size, code = (len(s) + 4) // 4 * 4, va in self.pairs
            at = put.get(s) if not code else None
            if at is None:
                at = place(size, page(va) if code else None)
                if at is not None:
                    b[self.off(at):self.off(at) + size] = s.ljust(size, b"\0")
                elif code and not page(va) == page(tail_at + len(tail)) == page(tail_at + len(tail) + size):
                    raise ValueError(f"no room in the 64 KB page of {va:#x} for {len(s)} bytes")
                else:
                    at = tail_at + len(tail)
                    tail += s.ljust(size, b"\0")
                put[s] = at
            for p in self.words.get(va, ()):
                o = self.off(p)
                struct.pack_into("<I", b, o, struct.unpack_from("<I", b, o)[0] + at - va)
            for p in self.pairs.get(va, ()):
                o = self.off(p)
                struct.pack_into("<H", b, o, (struct.unpack_from("<H", b, o)[0] + at - va) & 0xFFFF)
        return (self._extend(b, tail_at, tail) if tail else bytes(b)), len(tail)

    def _extend(self, b, tail_at, tail):
        """The last loaded segment grows over its zeroed memory to hold tail; what follows it in the file moves down."""
        k = max((i for i, p in enumerate(self.ph) if p[0] == 1), key=lambda i: self.ph[i][2])
        _, o, v, _, size, *_ = self.ph[k]
        end, full = o + size, tail_at - v + len(tail)
        grow = -(-(full - size) // 64) * 64
        full = size + grow
        struct.pack_into("<II", b, self.ph_at[k] + 16, full, full)
        for i, p in enumerate(self.ph):
            if i != k and p[1] >= end:
                struct.pack_into("<I", b, self.ph_at[i] + 4, p[1] + grow)
        sh_at, sh_size, sh_n = struct.unpack_from("<I", b, 32)[0], *struct.unpack_from("<HH", b, 46)
        for i in range(sh_n):
            p = sh_at + sh_size * i + 16
            if struct.unpack_from("<I", b, p)[0] >= end:
                struct.pack_into("<I", b, p, struct.unpack_from("<I", b, p)[0] + grow)
        if sh_n and sh_at >= end:
            struct.pack_into("<I", b, 32, sh_at + grow)
        return bytes(b[:end]) + (bytes(tail_at - v - size) + bytes(tail)).ljust(grow, b"\0") + bytes(b[end:])
