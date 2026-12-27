"""One-command check (the pre-commit hook runs this).

    python -X utf8 tools/check.py        exit 1 on any mismatch

- identity: the original disc taken apart to the innermost files and rebuilt has the original's SHA-1
- widths (tools/fit.py check): every line has a measured box and the English fits it
- text (tools/text.py test): script/ matches the disc, no Japanese is left out, every string can be replaced"""
import subprocess
import sys
from pathlib import Path

import check_rom
import disc
import gfx
import pmf_sub

ROOT = Path(__file__).resolve().parents[1]


def media():
    """All redrawn textures and movie subtitle sources the build consumes are present."""
    need = {Path(p).name for p in gfx.MEMBERS.values()} | {"common.png"}
    missing = [n for n in sorted(need) if not (ROOT / "gfx" / n).is_file()]
    missing += [f"movie_subs/{mv}.tsv" for mv in pmf_sub.MOVIES if not (ROOT / "gfx/movie_subs" / f"{mv}.tsv").is_file()]
    if missing:
        print("media: missing", ", ".join(missing))
    return not missing


def tests():
    """Run tests/ (unittest); the pre-commit hook must reject a failing test there."""
    if not (ROOT / "tests").is_dir():
        return True
    r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                       cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout + r.stderr)
    return r.returncode == 0


def main():
    check_rom.check()
    text = subprocess.Popen([sys.executable, "-X", "utf8", str(Path(__file__).with_name("text.py")), "test"])
    fit = subprocess.Popen([sys.executable, "-X", "utf8", str(Path(__file__).with_name("fit.py")), "check"])
    lint = subprocess.Popen([sys.executable, "-X", "utf8", str(Path(__file__).with_name("batches.py")), "lint"])
    ok, seen, _ = disc.identity()
    print(f"identity {'ok' if ok else 'FAILED'}; {seen}")
    if (text.wait() | fit.wait() | lint.wait() or not ok or seen["script"] != 1653 or not tests()
            or not media()):
        sys.exit(1)
    built = ROOT / "build/tow_rm2_en.iso"
    if built.is_file():
        r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/romdiff.py")], cwd=ROOT)
        if r.returncode:
            sys.exit(1)


if __name__ == "__main__":
    main()
