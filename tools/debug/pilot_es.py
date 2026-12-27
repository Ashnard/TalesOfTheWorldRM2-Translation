"""Capture Spanish pilot conversations after jump.py setup on preview_es419.iso."""
from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys

import jump


def capture(item):
    scene, pages = item
    dest = jump.OUT / scene
    dest.mkdir(parents=True, exist_ok=True)
    start = 1750 if scene == "ev0000" else 930
    row = dict(name=scene, kind="scene", arg=scene, route=f".{start} ! " + "circle:850 ! " * (pages - 1))
    error = jump.play(row, "build/preview_es419.iso")
    if error:
        raise RuntimeError(error)
    subprocess.run([sys.executable, "-X", "utf8", "tools/skill.py", "sheet.py", *row["shots"],
                    "--crop", "80,196,330,76", "--cols", "2", "--max", "20",
                    "--out", str(dest / "sheet.png")], check=True)


if __name__ == "__main__":
    jump.STATES = jump.ROOT / "work/states/es-419/preview_es419"
    jump.OUT = jump.ROOT / "work/qa/es-419/preview_es419/lectura"
    scenes = {"ev0000": 3, "ev0001": 7, "ev0003": 9, "ev0008": 8,
              "ev0011": 4, "ev0101": 6, "cv25_03": 20}
    with ThreadPoolExecutor(3) as workers:
        list(workers.map(capture, scenes.items()))
