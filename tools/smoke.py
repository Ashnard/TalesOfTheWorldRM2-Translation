"""Boot a build headless to the first text box; exit 1 on failure.

    python -X utf8 tools/smoke.py [ISO]      default: the original disc named in rom.sha1"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
iso = sys.argv[1] if sys.argv[1:] else (ROOT / "rom.sha1").read_text(encoding="utf-8").split(None, 1)[1].strip()
sys.exit(subprocess.run([sys.executable, "-X", "utf8", "tools/skill.py", "emu.py", iso, "--out", "work/qa/smoke",
                         "--route", "tools/routes/boot.txt", "--smoke"], cwd=ROOT).returncode)
