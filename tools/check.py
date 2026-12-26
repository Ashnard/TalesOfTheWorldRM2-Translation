"""One-command check (the pre-commit hook runs this).

    python -X utf8 tools/check.py        exit 1 on any mismatch

- identity: the original disc taken apart to the innermost files and rebuilt has the original's SHA-1
- text (tools/text.py test): script/ matches the disc, no Japanese is left out, every string can be replaced"""
import subprocess
import sys
from pathlib import Path

import check_rom
import disc


def main():
    check_rom.check()
    text = subprocess.Popen([sys.executable, "-X", "utf8", str(Path(__file__).with_name("text.py")), "test"])
    ok, seen, _ = disc.identity()
    print(f"identity {'ok' if ok else 'FAILED'}; {seen}")
    if text.wait() or not ok or seen["script"] != 1653:
        sys.exit(1)


if __name__ == "__main__":
    main()
