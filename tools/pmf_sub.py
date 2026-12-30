"""Burn subtitles into the voiced movies (PSMF/PMF, H.264 + ATRAC3+).

    python -X utf8 tools/pmf_sub.py build ev0012 [ev0013 ...]
    python -X utf8 tools/pmf_sub.py build-all

Reads gfx/movie_subs/<movie>.tsv (start, end, text; \\n = line break), renders an ASS script, has
ffmpeg burn it into the decoded video and re-encode H.264 at the original's frame count/keyframes, and
repackages the new video elementary stream into the original PMF's video PES packets.  Audio packs, pack
headers, pack offsets and PES timestamps stay byte-identical; the output has the same byte size as the
original.  Output: work/movie/out/<movie>.pmf, consumed by tools/build.py."""
import mmap
import re
import subprocess
import sys
from pathlib import Path

from PIL import ImageFont

import disc
import formats

ROOT = Path(__file__).resolve().parents[1]
FFMPEG = ROOT / "tools/ffmpeg/ffmpeg.exe"
FFPROBE = ROOT / "tools/ffmpeg/ffprobe.exe"
SUBS = ROOT / "gfx/movie_subs"
MONTH_CARD = "One month later"
WORK = ROOT / "work/movie"
IN = WORK / "in"
OUT = WORK / "out"
TMP = WORK / "tmp"
FONT = ROOT / "fonts/LiberationSans-Regular.ttf"
FPS = 30000 / 1001
MOVIES = ["ev0012", "ev0013", "ev0709", "ev2811", "ev3002", "ev3003"]


def movie_name(path):
    p = path.replace("\\", "/")
    if p.lower().startswith("/psp_game/usrdir/movie/") and p.lower().endswith(".pmf"):
        stem = p.rsplit("/", 1)[-1][:-4]
        if stem in MOVIES:
            return stem
    return None


def iso_bytes(path):
    iso, _ = disc.original()
    with open(iso, "rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        for p, lba, size, _ in disc.listing(m):
            if p.lower() == path.lower():
                return bytes(m[lba * disc.SECTOR:lba * disc.SECTOR + size])
    raise FileNotFoundError(path)


def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def make_ass(movie, out):
    font = ImageFont.truetype(str(FONT), 18)
    max_w = 440
    events = []
    for line in (SUBS / f"{movie}.tsv").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        start, end, text = line.split("\t", 2)
        s, e = float(start), float(end)
        if e - s < 0.7:
            e = s + 0.7
        text = text.replace("￥", "♥").strip()
        # wrap each explicit line to max_w and keep at most two lines where possible
        paras = text.split("\\n")
        lines = []
        for para in paras:
            words = para.split(" ")
            cur = ""
            for w in words:
                test = (cur + " " + w) if cur else w
                if font.getlength(test) <= max_w or not cur:
                    cur = test
                else:
                    lines.append(cur)
                    cur = w
            if cur:
                lines.append(cur)
        if len(lines) > 2:
            words = " ".join(lines).split(" ")
            best = None
            for i in range(1, len(words)):
                a, b = " ".join(words[:i]), " ".join(words[i:])
                if font.getlength(a) <= max_w and font.getlength(b) <= max_w:
                    sc = abs(font.getlength(a) - font.getlength(b))
                    if best is None or sc < best[0]:
                        best = (sc, [a, b])
            if best:
                lines = best[1]
        events.append((s, e, "\\N".join(lines)))
    for i in range(len(events) - 1):
        if events[i][1] > events[i + 1][0]:
            events[i] = (events[i][0], max(events[i][0] + 0.5, events[i + 1][0] - 0.02), events[i][2])
    header = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 480\nPlayResY: 272\nWrapStyle: 2\n"
        "ScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Default,Liberation Sans,18,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,"
        "100,100,0,0,1,2,1,2,20,20,14,1\n\n[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    body = "\n".join(f"Dialogue: 0,{ts(s)},{ts(e)},Default,,0,0,0,,{t}" for s, e, t in events)
    out.write_text(header + body + "\n", encoding="utf-8")


def pts5(b):
    b0, b1, b2, b3, b4 = b[:5]
    return (((b0 >> 1) & 7) << 30) | (b1 << 22) | ((b2 >> 1) << 15) | (b3 << 7) | (b4 >> 1)


def parse_pack(p):
    plen = 14 + (p[13] & 7)
    pos = plen
    out = []
    while pos + 6 <= len(p) and p[pos:pos + 3] == b"\x00\x00\x01":
        sid = p[pos + 3]
        if sid == 0xB9:
            break
        ln = int.from_bytes(p[pos + 4:pos + 6], "big")
        if sid == 0xBB:
            pos += 6 + ln
            continue
        if sid == 0xBF:
            out.append(dict(kind="priv2", start=pos, end=pos + 6 + ln, sid=sid))
            pos += 6 + ln
            continue
        out.append(dict(kind={0xE0: "v", 0xBD: "a", 0xBE: "pad"}.get(sid, hex(sid)),
                        start=pos, end=pos + 6 + ln, sid=sid, length=ln))
        pos += 6 + ln
    return out


def layout(data):
    """Read this game's private_stream_2 GOP tables and video PES payload ranges."""
    slots, tables, stamps = [], [], {}
    size = 0
    for base in range(2048, len(data), 2048):
        for pk in parse_pack(data[base:base + 2048]):
            pos = base + pk["start"]
            end = base + pk["end"]
            if pk["kind"] == "priv2":
                table = pos + 6
                count = int.from_bytes(data[table+16:table+18], "big")
                if data[table:table+2] != b"\x01\xe0" or table + 18 + 4 * count != end:
                    raise ValueError("unexpected PMF frame index")
                tables.append((size, table, count))
            elif pk["kind"] == "v":
                start = pos + 9 + data[pos+8]
                if data[pos+7] & 128:
                    pts = pts5(data[pos+9:pos+14])
                    frame, rem = divmod(pts - 90000, 3003)
                    if rem:
                        raise ValueError("unexpected PMF timestamp")
                    stamps[frame] = size
                size += end - start
                slots.append((size, start, end))
    return slots, tables, stamps


def offsets(raw):
    return [m.start() for m in re.finditer(b"\0\0\0\1\x09", raw)] + [len(raw)]


def index_video(data, slots, tables, stamps, raw):
    """Recompute frame lengths and the sectors containing the first four frame ends."""
    import bisect
    au = offsets(raw)
    frame = 0
    for size, table, count in tables:
        if au[frame] != size or raw[size+5] != 0x10 or stamps.get(frame) != size:
            raise ValueError(f"misaligned GOP at frame {frame}")
        for j in range(count):
            end = au[frame+1]
            length = end - au[frame]
            if frame in stamps and bisect.bisect_left(au, stamps[frame]) != frame:
                raise ValueError(f"misaligned timestamp at frame {frame}")
            if j < 4:
                sector = slots[bisect.bisect_left(slots, (end,))][1] // 2048
                pos = table + 2 + j * 2
                data[pos:pos+2] = (sector - table // 2048).to_bytes(2, "big")
            pos = table + 18 + j * 4
            data[pos:pos+4] = (0x800000 | length).to_bytes(4, "big")
            frame += 1
    if frame != len(au)-1 or len(raw) != slots[-1][0]:
        raise ValueError("PMF frame or payload count mismatch")


def prepare(movie):
    IN.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    orig = IN / f"{movie}.pmf"
    if not orig.exists() or orig.stat().st_size != len(iso_bytes(f"/PSP_GAME/USRDIR/movie/{movie}.pmf")):
        orig.write_bytes(iso_bytes(f"/PSP_GAME/USRDIR/movie/{movie}.pmf"))
    ass = TMP / f"{movie}.ass"
    make_ass(movie, ass)
    return orig, ass


def encode(movie, orig, ass, keys, frames, crf):
    # Schedule just before the frame to avoid rounding a timestamp up one frame.
    times = ",".join(f"{(k - 0.25) / FPS:.6f}" for k in keys[1:])
    vf = f"ass={ass.relative_to(ROOT).as_posix()}:fontsdir=fonts"
    if movie == "ev3003":  # replace the baked Japanese title card (frames 0-194)
        vf = ("drawbox=x=110:y=88:w=260:h=82:color=black:t=fill:enable='lt(t,6.5)',"
              f"drawtext=fontfile=fonts/LiberationSans-Regular.ttf:text='{MONTH_CARD}':"
              "fontcolor=white:fontsize=36:x=(w-text_w)/2:y=(h-text_h)/2-6:enable='lt(t,6.5)',"
              + vf)
    cmd = [
        str(FFMPEG), "-loglevel", "error", "-i", str(orig), "-an", "-vf", "setpts=PTS-STARTPTS," + vf,
        "-c:v", "libx264", "-preset", "fast", "-crf", str(crf),
        "-profile:v", "main", "-level", "2.1", "-pix_fmt", "yuv420p", "-r", "30000/1001",
        "-frames:v", str(frames), "-force_key_frames", times, "-forced-idr", "1",
        "-x264-params", "aud=1:bframes=0:ref=1:weightp=0:scenecut=0:keyint=250:repeat-headers=1:"
                        "pic-struct=1:nal-hrd=vbr:vbv-maxrate=2000:vbv-bufsize=2000",
        "-f", "h264", "pipe:1",
    ]
    raw = subprocess.check_output(cmd, cwd=ROOT)
    au = offsets(raw)
    actual = [i for i, x in enumerate(au[:-1]) if raw[x+5] == 16]
    if len(au) != frames+1 or actual != keys:
        raise ValueError(f"{movie}: {len(au)-1}/{frames} frames, keys {actual} vs {keys}")
    return [raw[a:b] for a, b in zip(au, au[1:])]


def pad(frame, n):
    # Keep the coded slice as the final NAL of each picture, as on disc.
    return frame + bytes(n)


def fit_group(frames, budget, tail):
    # The next timestamped PES may begin in the previous frame. Keep that
    # frame crossing the packet boundary so the PTS still names the next AU.
    spare = budget - sum(map(len, frames))
    reserve = max(0, tail + 1 - len(frames[-1]))
    if spare < reserve:
        return None
    each, extra = divmod(spare - reserve, len(frames))
    result = [pad(f, each + (i < extra) + (reserve if i == len(frames)-1 else 0))
              for i, f in enumerate(frames)]
    return b"".join(result)


def build(movie, force=False):
    out = OUT / f"{movie}.pmf"
    src = SUBS / f"{movie}.tsv"
    if not force and out.exists() and out.stat().st_mtime >= max(src.stat().st_mtime, Path(__file__).stat().st_mtime):
        return out
    orig, ass = prepare(movie)
    data = bytearray(orig.read_bytes())
    slots, tables, stamps = layout(data)
    raw = b"".join(data[a:b] for _, a, b in slots)
    au = offsets(raw)
    keys = [au.index(size) for size, _, _ in tables]
    count = len(au)-1
    cuts = sorted(stamps) + [count]
    groups = list(zip(keys, keys[1:] + [count]))
    chosen = {}
    for crf in (18, 22, 26, 30, 34, 38, 42, 46, 50):
        frames = encode(movie, orig, ass, keys, count, crf)
        for first, last in groups:
            if first in chosen:
                continue
            parts = []
            for a, b in zip(cuts, cuts[1:]):
                if first <= a < last:
                    part = fit_group(frames[a:b], au[b]-au[a], au[b]-stamps.get(b, au[b]))
                    if part is None:
                        break
                    parts.append(part)
            else:
                chosen[first] = b"".join(parts)
        print(f"{movie} CRF {crf}: {len(chosen)}/{len(keys)} GOPs fit", flush=True)
        if len(chosen) == len(keys):
            break
    if len(chosen) != len(keys):
        raise ValueError(f"{movie}: GOPs too large at {set(keys)-chosen.keys()}")
    video = b"".join(chosen[k] for k in keys)
    index_video(data, slots, tables, stamps, video)
    for end, a, b in slots:
        data[a:b] = video[end-(b-a):end]
    out.write_bytes(data)
    return out


def main():
    args = sys.argv[1:]
    if not args or args[0] not in ("build", "build-all"):
        print(__doc__)
        return 2
    force = "--force" in args
    movies = MOVIES if args[0] == "build-all" else [a for a in args[1:] if not a.startswith("--")]
    for mv in movies:
        build(mv, force)
    return 0


if __name__ == "__main__":
    sys.exit(main())
