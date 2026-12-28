"""Burn subtitles into the voiced movies (PSMF/PMF, H.264 + ATRAC3+).

    python -X utf8 tools/pmf_sub.py build ev0012 [ev0013 ...]
    python -X utf8 tools/pmf_sub.py build-all

Reads gfx/movie_subs/<movie>.tsv (start, end, English; \\n = line break), renders an ASS script, has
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


def ffprobe_frames(path):
    out = subprocess.run([str(FFPROBE), "-v", "error", "-select_streams", "v:0",
                          "-show_entries", "frame=key_frame,pts", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, cwd=ROOT).stdout
    frames, keys = [], []
    for i, line in enumerate(out.strip().splitlines()):
        parts = line.split(",")
        if len(parts) < 2:
            continue
        frames.append(int(parts[1]))
        if parts[0] == "1":
            keys.append(i)
    return frames, keys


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


def encode(movie, orig, ass, bitrate_kbps, raw_path):
    frames, keys = ffprobe_frames(orig)
    plog = TMP / f"{movie}_2pass"
    vf = f"ass={ass.relative_to(ROOT).as_posix()}:fontsdir=fonts"
    if movie == "ev3003":  # replace the baked Japanese title card (frames 0-194)
        vf = ("drawbox=x=110:y=88:w=260:h=82:color=black:t=fill:enable='lt(t,6.5)',"
              f"drawtext=fontfile=fonts/LiberationSans-Regular.ttf:text='{MONTH_CARD}':"
              "fontcolor=white:fontsize=36:x=(w-text_w)/2:y=(h-text_h)/2-6:enable='lt(t,6.5)',"
              + vf)
    common = [
        str(FFMPEG), "-hide_banner", "-loglevel", "error", "-y", "-i", str(orig), "-an",
        "-c:v", "libx264", "-preset", "medium", "-b:v", f"{max(50, int(bitrate_kbps))}k",
        "-profile:v", "main", "-level", "2.1", "-pix_fmt", "yuv420p", "-r", "30000/1001",
        "-frames:v", str(len(frames)),
        "-vf", vf,
        "-x264-params", "aud=1:bframes=0:scenecut=0:keyint=250:min-keyint=25:repeat-headers=1",
    ]
    for passn, out in (("1", TMP / f"{movie}_pass1.264"), ("2", raw_path)):
        cmd = common + ["-pass", passn, "-passlogfile", str(plog), "-f", "h264", str(out)]
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f"ffmpeg {movie} pass {passn} failed: {r.stderr[-800:]}")
    # verify AU count equals frame count
    raw = raw_path.read_bytes()
    aus = len(re.findall(b"\x00\x00\x00\x01\x09", raw))
    if aus != len(frames):
        raise RuntimeError(f"{movie}: encoded {aus} AUs, original has {len(frames)} frames")
    return raw


def remux(orig_bytes, raw, frames):
    header = orig_bytes[:0x800]
    npacks = (len(orig_bytes) - 0x800) // 2048
    packs = [bytearray(orig_bytes[0x800 + i * 2048:0x800 + (i + 1) * 2048]) for i in range(npacks)]
    pts_to_idx = {p: i for i, p in enumerate(frames)}
    slots = []
    ts_hdrs = []
    ts_frames = []
    for pi, p in enumerate(packs):
        pks = parse_pack(p)
        vps = [pk for pk in pks if pk["kind"] == "v"]
        if not vps:
            continue
        assert len(vps) == 1, (pi, vps)
        pk = vps[0]
        pos = pk["start"]
        assert p[pos:pos + 4] == b"\x00\x00\x01\xe0"
        f1 = p[pos + 6]
        assert f1 & 0xC0 == 0x80, (pi, hex(f1))
        hl = p[pos + 8]
        pstart = pos + 9 + hl
        hdr_bytes = bytes(p[pos + 6:pstart])
        flags2 = p[pos + 7]
        cap_after = 2048 - pos - 6
        payload_len = pk["end"] - pstart
        slots.append(dict(pi=pi, start=pos, hdr=hdr_bytes, flags2=flags2,
                          capacity_after=cap_after, payload_len=payload_len))
        if flags2 & 0x80:
            pts = pts5(p[pos + 9:pos + 14])
            if pts not in pts_to_idx:
                raise RuntimeError(f"unmatched PTS {pts} in pack {pi}")
            ts_hdrs.append(hdr_bytes)
            ts_frames.append(pts_to_idx[pts])
    if ts_frames[0] != 0:
        raise RuntimeError("first timestamp packet is not frame 0")
    if any(b <= a for a, b in zip(ts_frames, ts_frames[1:])):
        raise RuntimeError("timestamp PES frames are not increasing")
    au = [m.start() for m in re.finditer(b"\x00\x00\x00\x01\x09", raw)]
    if len(au) != len(frames):
        raise RuntimeError(f"AUs {len(au)} != frames {len(frames)}")
    au.append(len(raw))
    ts_offsets = [au[f] for f in ts_frames]
    pos = 0
    ti = 0
    total_payload = sum(s["payload_len"] for s in slots)
    normal_hdr = b"\x81\x00\x00"
    for si, s in enumerate(slots):
        pack = packs[s["pi"]]
        if pos >= len(raw):
            ln = s["capacity_after"]
            pack[s["start"]:] = b"\x00\x00\x01\xbe" + ln.to_bytes(2, "big") + b"\x00" * ln
            continue
        if ti < len(ts_offsets) and pos == ts_offsets[ti]:
            hdr = ts_hdrs[ti]
            ti += 1
        else:
            hdr = normal_hdr
        cap = s["capacity_after"] - len(hdr)
        limit = len(raw) - pos
        if ti < len(ts_offsets):
            nxt = ts_offsets[ti] - pos
            if nxt < 0:
                return None
            limit = min(limit, nxt)
        take = min(cap, limit)
        data = raw[pos:pos + take]
        pos += take
        if take < cap:
            data = data + b"\x00" * (cap - take)
        ln = s["capacity_after"]
        pack[s["start"]:] = b"\x00\x00\x01\xe0" + ln.to_bytes(2, "big") + hdr + data
        if ti < len(ts_offsets) and pos > ts_offsets[ti]:
            return None
    if pos != len(raw) or ti != len(ts_offsets):
        return None
    return header + b"".join(packs), total_payload


def payload_total(orig_bytes):
    npacks = (len(orig_bytes) - 0x800) // 2048
    total = 0
    for i in range(npacks):
        p = orig_bytes[0x800 + i * 2048:0x800 + (i + 1) * 2048]
        for pk in parse_pack(p):
            if pk["kind"] == "v":
                pos = pk["start"]
                hl = p[pos + 8]
                total += pk["end"] - (pos + 9 + hl)
    return total


def build(movie, force=False):
    out = OUT / f"{movie}.pmf"
    src = SUBS / f"{movie}.tsv"
    if not force and out.exists() and out.stat().st_mtime >= max(src.stat().st_mtime, Path(__file__).stat().st_mtime):
        return out
    orig, ass = prepare(movie)
    orig_bytes = orig.read_bytes()
    frames, keys = ffprobe_frames(orig)
    duration = len(frames) / FPS
    bitrate_kbps = payload_total(orig_bytes) * 8 / duration / 1000 * 0.88
    for attempt in range(5):
        raw_path = TMP / f"{movie}.264"
        raw = encode(movie, orig, ass, bitrate_kbps, raw_path)
        res = remux(orig_bytes, raw, frames)
        if res is not None:
            packed, _ = res
            out.write_bytes(packed)
            print(f"{movie}: {len(packed)} bytes, {len(frames)} frames, {int(bitrate_kbps)}k")
            return out
        print(f"{movie}: pack did not fit at {int(bitrate_kbps)}k; lowering bitrate", flush=True)
        bitrate_kbps *= 0.92
    raise RuntimeError(f"{movie}: could not pack re-encoded video")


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
