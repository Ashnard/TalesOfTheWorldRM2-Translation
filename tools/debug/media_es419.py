"""Play the localized PMFs via the title player in disposable copies of the media preview."""
import mmap
import shutil
import tempfile
from pathlib import Path

import warp
import disc
import formats
import jump

ISO = warp.ROOT / "build/media_preview_es419.iso"
OUT = warp.ROOT / "work/qa/es-419" / ISO.stem / "movies"


def play(movie):
    out = OUT / movie
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        copy = Path(tmp) / ISO.name
        shutil.copyfile(ISO, copy)
        with copy.open("r+b") as f, mmap.mmap(f.fileno(), 0) as data:
            records = {name: at for name, _, _, at in disc.listing(data)}
            title = records["/PSP_GAME/USRDIR/title/title.pmf"]
            src = records[f"/PSP_GAME/USRDIR/movie/{movie}.pmf"]
            # Copy both endian versions of the extent and size only.
            data[title+2:title+18] = data[src+2:src+18]
        driver = warp.Driver(copy, out)
        try:
            frames = set(range(720, 1500, 180))
            if movie in ("ev0012", "ev0013", "ev0709", "ev2811"):
                path = warp.ROOT / "locales/es-419/gfx/movie_subs" / (movie + ".tsv")
                for row in path.read_text(encoding="utf-8").splitlines():
                    start, end, _ = row.split("\t")
                    # Title player starts near vblank 810 in the QA fork (60 Hz).
                    frames.add(810 + round(30 * (float(start) + float(end))))
            for frame in sorted(frames):
                driver.step(frame - driver.f)
                driver.shot()
        finally:
            driver.run.close()
    print(movie, len(driver.shots), flush=True)


def texture_cards():
    """Exercise texture decoding in ev0807, without needing puzzle or multiplayer saves."""
    out = OUT.parent / "cards"
    out.mkdir(parents=True, exist_ok=True)
    hall = warp.ROOT / "work/states/es-419" / ISO.stem / "hall.ppst"
    if not hall.exists() or hall.stat().st_mtime < ISO.stat().st_mtime:
        raise SystemExit("Run jump.py setup --lang es-419 --rom build/media_preview_es419.iso first")
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        copy = Path(tmp) / ISO.name
        shutil.copyfile(ISO, copy)
        with ISO.open("rb") as source, mmap.mmap(source.fileno(), 0, access=mmap.ACCESS_READ) as data:
            files = {p: (l * disc.SECTOR, n, at) for p, l, n, at in disc.listing(data)}
            scene = "/PSP_GAME/USRDIR/facechat/ev0807.arc"
            loc, size, _ = files[scene]
            original = data[loc:loc+size]
            textures = {}
            for arc in ("puzzle/hex_help.arc", "common/network.arc"):
                start, length, _ = files["/PSP_GAME/USRDIR/" + arc]
                for name, raw in formats.walk(data[start:start+length], arc):
                    if Path(name).name in ("hex_help_0.ppt.gz", "hex_help_1.ppt.gz", "mercenary_bg14.ppt"):
                        textures[Path(name).name.split(".")[0]] = raw
        assert len(textures) == 3
        for label, raw in textures.items():
            # The hall state caches disc extents. Compress blank portrait pixels
            # to make room in place; stop before those portraits would appear.
            def edit(path, data):
                if path.endswith("/telop1.ppt"):
                    return raw
                if "/FACE" in path and data.startswith(b"ppt"):
                    return data[:32] + bytes(len(data)-32)
            blob = disc.rebuild(scene, original, edit)
            assert len(blob) <= size, (label, len(blob), size)
            with copy.open("r+b") as dest:
                dest.seek(loc)
                dest.write(blob.ljust(size, b"\0"))
            d = jump.Jump(copy, out / label, state=str(hall))
            try:
                jump.play_scene(d, "ev0807")
                d.shot()
            finally:
                d.run.close()


if __name__ == "__main__":
    for name in ("ev0012", "ev0013", "ev0709", "ev2811", "ev3002", "ev3003"):
        play(name)
    texture_cards()
