"""Where the translate-retro-game skill lives. Repo scripts do `from skill import SKILL`; `python tools/skill.py` prints it.
`python tools/skill.py qa_gate.py check ...` runs a skill script from any shell.

This repo uses a project-local install (skills-lock.json), not the plugin. Env TRANSLATE_SKILL overrides it.
"""
import os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.environ.get("TRANSLATE_SKILL") or os.path.join(ROOT, ".agents", "skills", "translate-retro-game")
if not os.path.isfile(os.path.join(SKILL, "SKILL.md")):
    sys.exit(f"translate-retro-game skill not found at {SKILL}: install it, or set TRANSLATE_SKILL to its folder")
SCRIPTS = os.path.join(SKILL, "scripts")
# this repo's own headless PPSSPP (the skill otherwise looks in a machine-wide folder)
os.environ.setdefault("PPSSPP_HEADLESS", os.path.join(ROOT, "tools", "ppsspp-headless", "PPSSPPHeadless.exe"))

if __name__ == "__main__":
    if sys.argv[1:]:
        sys.exit(subprocess.run([sys.executable, "-X", "utf8", os.path.join(SCRIPTS, sys.argv[1]), *sys.argv[2:]]).returncode)
    print(SKILL.replace("\\", "/"))
