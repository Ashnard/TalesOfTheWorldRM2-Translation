"""Produce isolated Spanish pilot media without changing any disc or movie cache."""
import subprocess
from pathlib import Path

import gfx
import pmf_sub as pmf
import ppt


def main():
    path = Path("docs/es-419/piloto")
    tmp = Path("work/es-419/pilot")
    tmp.mkdir(parents=True, exist_ok=True)
    raw = gfx.member_bytes("/PSP_GAME/USRDIR/facechat/ev0807.arc", "/telop1.ppt")
    label = gfx.redraw_telop(ppt.decode(raw), "— Mientras tanto —")
    packed = ppt.encode(label, raw)
    ppt.decode(packed).save(path / "mientras.png")
    pmf.SUBS = path
    src, ass = tmp / "ev0012.pmf", tmp / "ev0012.ass"
    src.write_bytes(pmf.iso_bytes("/PSP_GAME/USRDIR/movie/ev0012.pmf"))
    pmf.make_ass("ev0012", ass)
    cmd = [str(pmf.FFMPEG), "-y", "-loglevel", "error", "-i"]
    out = tmp / "ev0012.mp4"
    subprocess.run(cmd + [str(src), "-an", "-t", "19.56", "-vf",
                          f"ass={ass.as_posix()}:fontsdir=fonts", "-c:v", "libx264",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)], check=True)
    for i, sec in enumerate((4, 11, 15, 18)):
        subprocess.run(cmd + [str(out), "-ss", str(sec), "-frames:v", "1",
                              str(tmp / f"sub{i}.png")], check=True)


if __name__ == "__main__":
    main()
