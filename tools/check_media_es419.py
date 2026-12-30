"""Check Spanish textures and timed captions. Add --movies to verify the encoded PMFs."""
import argparse
import subprocess

from PIL import ImageFont

import es419
import gfx
import pmf_audio
import pmf_sub as pmf
import ppt


def check_subs(movie, out):
    name = movie + ".tsv"
    source = (gfx.ROOT / "gfx/movie_subs" / name).read_text(encoding="utf-8").splitlines()
    rows = (pmf.SUBS / name).read_text(encoding="utf-8").splitlines()
    if movie == "ev0012":
        pilot = (gfx.ROOT / "docs/es-419/piloto" / name).read_text(encoding="utf-8").splitlines()
        expected = [r.split("\t")[2] for r in pilot]
        # The pilot predates the 2.66-second flag cue introduced in 1.1.1.
        expected[1] = "¡Miren la bandera del barco en apuros!"
        assert [r.split("\t")[2] for r in rows[:len(pilot)]] == expected
    ass = out / (movie + ".ass")
    pmf.make_ass(movie, ass)
    events = [s for s in ass.read_text(encoding="utf-8").splitlines() if s.startswith("Dialogue:")]
    font = ImageFont.truetype(str(pmf.FONT), 18)
    end = 0
    for ref, row, event in zip(source, rows, events, strict=True):
        a, b, text = row.split("\t")
        assert [a, b] == ref.split("\t")[:2], row
        assert end <= float(a) < float(b) and float(b) - float(a) >= 0.699, row
        end = float(b)
        lines = event.split(",", 9)[9].split(r"\N")
        assert 1 <= len(lines) <= 2 and all(s and font.getlength(s) <= 440 for s in lines), row
        assert len(text.replace(r"\n", " ")) / (end - float(a)) <= 18, row
    print(movie, len(rows), "cues")
    return end


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--movies", action="store_true")
    args = parser.parse_args()
    es419.media()
    out = es419.WORK / "media-check"
    out.mkdir(parents=True, exist_ok=True)
    for movie in pmf.MOVIES:
        end = check_subs(movie, out)
        if args.movies:
            path = pmf.build(movie)
            orig = pmf.iso_bytes("/PSP_GAME/USRDIR/movie/" + path.name)
            encoded = path.read_bytes()
            assert len(encoded) == len(orig)
            audio = pmf_audio.frames(orig)
            assert audio and audio == pmf_audio.frames(encoded)
            # Some remuxed frames have no individual PTS. Count decoded frames.
            count = int(subprocess.check_output([
                str(pmf.FFPROBE), "-v", "error", "-select_streams", "v:0", "-count_frames",
                "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", str(path)]))
            slots, _, _ = pmf.layout(orig)
            orig_count = len(pmf.offsets(b"".join(orig[a:b] for _, a, b in slots))) - 1
            assert count == orig_count
            assert end <= count / pmf.FPS + 0.05, movie
            print(movie, count, "frames, audio identical")
    boot = gfx.patch_boot(gfx.iso_bytes("/PSP_GAME/SYSDIR/BOOT.BIN"))
    _, members = gfx.formats.parse_ezbind(boot[0x332874:])
    ppt.decode(gfx.formats.gunzip(dict(members)[b"common.ppt"])).save(out / "common.png")
    for path, name in gfx.MEMBERS.items():
        arc, member = path.rsplit("/", 1)
        raw = gfx.member_bytes(arc, "/" + member)
        encoded = gfx.visit(path, raw)
        assert len(encoded) == len(raw), path
        ppt.decode(encoded).save(out / name)
    print(len(gfx.MEMBERS), "archive textures + common.ppt")


if __name__ == "__main__":
    main()
