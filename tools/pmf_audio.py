"""Pull the ATRAC3+ sound out of a PSP movie (ffmpeg cannot see it inside a .pmf) into an .at3 that ffmpeg decodes.

    python -X utf8 tools/pmf_audio.py MOVIE.pmf OUT.at3"""
import struct
import sys
from pathlib import Path

GUID = bytes.fromhex("bfaa23e958cb7144a119fffa01e4ce62")  # ATRAC3+


def frames(b):
    """MPEG program stream -> list of raw ATRAC3+ frames."""
    i, out = 2048, bytearray()
    while i < len(b) - 6:
        if b[i:i + 3] != b"\0\0\1":
            i += 1
            continue
        sid = b[i + 3]
        if sid == 0xBA:
            i += 14 + (b[i + 13] & 7)
            continue
        if sid == 0xB9:
            break
        n = 6 + struct.unpack_from(">H", b, i + 4)[0]
        if sid == 0xBD:
            out += b[i + 9 + b[i + 8] + 4:i + n]  # 4-byte private-stream header
        i += n
    res, i = [], 0
    while i + 8 <= len(out):
        assert out[i:i + 2] == b"\x0f\xd0", hex(i)
        size = ((struct.unpack_from(">H", out, i + 2)[0] & 0x3FF) + 1) * 8
        res.append(bytes(out[i + 8:i + 8 + size]))
        i += 8 + size
    return res


def main():
    fr = frames(Path(sys.argv[1]).read_bytes())
    size = len(fr[0])
    assert all(len(x) == size for x in fr[:-1])
    if len(fr[-1]) != size:
        fr.pop()
    fmt = struct.pack("<HHIIHHHHI", 0xFFFE, 2, 44100, 44100 * size // 2048, size, 0, 34, 2048, 3) + GUID
    fmt += struct.pack("<HH", 1, 0x285C) + b"\0" * 8
    fact, data = struct.pack("<II", len(fr) * 2048, 0), b"".join(fr)
    body = b"WAVE" + b"".join(k + struct.pack("<I", len(v)) + v for k, v in ((b"fmt ", fmt), (b"fact", fact), (b"data", data)))
    Path(sys.argv[2]).write_bytes(b"RIFF" + struct.pack("<I", len(body)) + body)
    print(f"{len(fr)} frames, {len(fr) * 2048 / 44100:.1f} s")


if __name__ == "__main__":
    main()
