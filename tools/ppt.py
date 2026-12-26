"""Decode the game's .ppt textures (not PowerPoint) to PNG. Layout: docs/re/graphics.md.

    python -X utf8 tools/ppt.py work/disc/PSP_GAME/USRDIR/title/title.arc work/tex     every texture in an archive"""
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import formats

BPP = {0: 16, 1: 16, 2: 16, 3: 32, 5: 8}  # 565, 5551, 4444, 8888, 8-bit palette


def decode(g):
    """Texture bytes -> RGBA image."""
    assert g[:4] == b"ppt\0", g[:4]
    fmt, w, h, clut = g[8], *struct.unpack_from("<HH", g, 12), struct.unpack_from("<I", g, 24)[0]
    row, rows = (w * BPP[fmt] // 8 + 15) // 16 * 16, (h + 7) // 8 * 8
    px = np.frombuffer(g[32:32 + row * rows].ljust(row * rows, b"\0"), np.uint8)
    px = px.reshape(rows // 8, row // 16, 8, 16).transpose(0, 2, 1, 3).reshape(rows, row)  # unswizzle 16x8 blocks
    if fmt == 3:
        out = px.reshape(rows, -1, 4)[:h, :w]
    elif fmt == 5:
        pal = np.frombuffer(g[clut + 16:clut + 16 + 1024].ljust(1024, b"\0"), np.uint8).reshape(256, 4)
        out = pal[px[:h, :w]]
    else:
        v = px.copy().view("<u2")[:h, :w].astype(np.uint32)
        bits = {0: (5, 6, 5, 0), 1: (5, 5, 5, 1), 2: (4, 4, 4, 4)}[fmt]
        chans, at = [], 0
        for n in bits:
            chans.append((v >> at & (1 << n) - 1) * 255 // ((1 << n) - 1) if n else np.full_like(v, 255))
            at += n
        out = np.stack(chans, -1).astype(np.uint8)
    return Image.fromarray(np.ascontiguousarray(out), "RGBA")


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for path, b in formats.walk(src.read_bytes(), src.name):
        if b[:4] == b"ppt\0":
            decode(b).save(out / (path.replace("/", "__") + ".png"))
            n += 1
    print(f"{n} textures -> {out}")


if __name__ == "__main__":
    main()
