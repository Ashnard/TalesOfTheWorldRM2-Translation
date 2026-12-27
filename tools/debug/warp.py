"""Jump to any story chapter from a cold boot, no save needed. How it works: docs/re/debug.md.

    python -X utf8 tools/debug/warp.py room [--rom ISO]            cold boot -> developers' debug room, saves the state
    python -X utf8 tools/debug/warp.py chapter 30 [--rom ISO]      from that state, start chapter 30 (--press: read on)

The disc image is not changed: ship rooms are pointed at the debug script mapShip_x1 in RAM. A state keeps the text and
code of the build it was made on, so run `room` again after every build."""
import argparse
import base64
import json
import shutil
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
from skill import SCRIPTS  # noqa: E402

sys.path.append(SCRIPTS)
import psp  # noqa: E402

BASE = 0x08804000       # load address of the executable
TABLE = 0x3231B0        # 0x23 rows of {s16 area, s16 room, u32 script name}
ROWS, SHIP = 0x23, 0x11
DEBUG_NAME = 0x426AD0   # vaddr of "mapShip_x1"
GO_ROOM = 0x16D614      # room change: a2 = room << 16 | entrance, as in the door table
TALK = 0x16C980         # talk to somebody: a2 = character id
HALL = 0x2005A         # what the deck's door leads to
DECK = 0x1005A          # the debug characters stand at marker 10010, on the deck
CHAPTERS = [1, *range(4, 25), *range(26, 31)]   # rows of the debug menu


class Driver:
    def __init__(self, iso, out, state=None):
        # A reused memory stick holds the fonts the emulator unpacked last time; it then opens the font another way,
        # and characters not drawn yet stay blank after a state load.
        shutil.rmtree(Path(out) / "memstick", ignore_errors=True)
        self.run = psp.Run(psp.find_emu(None), str(iso), str(out), state=state)
        self.f, self.every, self.shots = 0, 0, []

    def read(self, addr, n):
        return base64.b64decode(self.run.ws.call("memory.read", address=addr, size=n)["base64"])

    def write(self, addr, data):
        self.run.ws.call("memory.write", address=addr, base64=base64.b64encode(data).decode())

    def step(self, frames, keys=()):
        self.run.press(set(keys))
        end = self.f + frames
        while self.f < end:
            nxt = min(end, (self.f // self.every + 1) * self.every) if self.every else end
            self.run.run_to(nxt)
            self.f = nxt
            if self.every and nxt % self.every == 0:
                self.shot()

    def step_to(self, frames, dest, keys=(), addr=GO_ROOM, goto=None):
        """Like step(), but a door used meanwhile leads to dest. Returns True if one was used.
        With addr: whether that function, whose third argument is a destination or a person, was called;
        goto: run this function in its place."""
        ws, at, end = self.run.ws, BASE + addr, self.f + frames
        until, used = self.run.base + round(end * psp.FRAME_US), False
        self.run.press(set(keys))
        ws.call("cpu.breakpoint.add", address=at, enabled=True)
        while True:
            st = ws.call("cpu.status")
            if st["us"] >= until - 100:
                break
            if st["stepping"] and st.get("pc") == at and not used:
                if dest is not None:
                    ws.call("cpu.setReg", name="a2", value=dest)
                if goto is not None:
                    ws.call("cpu.setReg", name="pc", value=BASE + goto)
                ws.call("cpu.breakpoint.remove", address=at)
                used = True
            ws.call("cpu.runUntilTime", us=until)
            self.run.wait_stop(until)
        if not used:
            ws.call("cpu.breakpoint.remove", address=at)
        self.f = end
        return used

    def shot(self):
        self.shots.append(self.run.shot(f"f{self.f:06d}.png"))

    def tap(self, key, wait):
        self.step(5, [key])
        self.step(wait)


def to_new_game(d):
    """Cold boot -> title -> New Game -> default character confirmed."""
    d.step(900)
    d.tap("start", 300)
    d.tap("start", 300)
    for _ in range(5):
        d.tap("circle", 115)
    d.step(300)
    d.tap("circle", 150)
    for _ in range(10):
        d.tap("down", 15)
    d.step(30)
    d.tap("circle", 90)
    d.tap("up", 30)       # the prompt starts on "No"
    d.tap("circle", 120)


def redirect_rooms(d):
    """Point every ship room at the debug script. Returns {row: original name pointer}."""
    old = {}
    for i in range(ROWS):
        at = BASE + TABLE + 8 * i
        area, _, name = struct.unpack("<hhI", d.read(at, 8))
        if area == SHIP:
            assert d.read(name, 8) == b"mapShip_", hex(name)
            d.write(at + 4, struct.pack("<I", BASE + DEBUG_NAME))
            old[i] = name
    return old


def restore_rooms(d, old):
    for i, name in old.items():
        d.write(BASE + TABLE + 8 * int(i) + 4, struct.pack("<I", name))


def to_debug_room(d):
    """From New Game: skip the opening, leave the first room for the deck, end in front of Anise (chapter select)."""
    old = redirect_rooms(d)
    print(len(old), "rooms redirected")
    for _ in range(95):
        d.tap("circle", 35)
        d.tap("start", 35)
    for _ in range(30):       # the opening's length varies a little: try the door until it opens
        d.step(150, ["up"])
        d.step(10)
        if d.step_to(5, DECK, ["circle"]) or d.step_to(60, DECK):
            break
        d.tap("start", 30)
    else:
        d.shot()
        raise SystemExit("the door was never used: see the last shot")
    d.step(400)
    d.step(90, ["down"])
    d.step(25, ["left"])
    d.step(10)
    for _ in range(22):       # her introduction event
        d.tap("circle", 75)
    d.step(60)
    for key in ("left", "left", "left", "right", "right", "right"):   # face her again
        d.step(8, [key])
        d.step(10)
        if d.step_to(5, None, ["circle"], TALK) or d.step_to(20, None, (), TALK):
            d.step(300)       # "I decide the starting point"
            return old
    d.shot()
    raise SystemExit("Anise was not talked to: see the last shot")


def choose_chapter(d, n, old):
    """Pick chapter n, put the normal rooms back and go inside, where the story carries on."""
    d.tap("circle", 60)
    down = CHAPTERS.index(n)  # the menu wraps; after ~22 presses it may jump back to the top, so go the short way
    key, times = ("down", down) if down <= len(CHAPTERS) // 2 else ("up", len(CHAPTERS) - down)
    for _ in range(times):
        d.step(4, [key])
        d.step(12)
    d.step(20)
    d.shot()
    d.tap("circle", 90)
    restore_rooms(d, old)
    d.tap("circle", 60)
    if n == 30:               # starts its first scene at once
        return
    for _ in range(6):        # talking to Anise again uses the door instead: no walking, whose timing differs by build
        if d.step_to(5, HALL, ["circle"], TALK, GO_ROOM) or d.step_to(40, HALL, (), TALK, GO_ROOM):
            break
    else:
        d.shot()
        raise SystemExit("Anise was not talked to again: see the last shot")
    d.step(400)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["room", "chapter"])
    ap.add_argument("n", nargs="?", type=int, choices=CHAPTERS, metavar="CHAPTER")
    ap.add_argument("--rom", default=(ROOT / "rom.sha1").read_text(encoding="utf-8").split(None, 1)[1].strip())
    ap.add_argument("--state")
    ap.add_argument("--lang", choices=["en", "es-419"])
    ap.add_argument("--out")
    ap.add_argument("--frames", type=int, default=360, help="chapter: frames to run in the hall")
    ap.add_argument("--press", action="store_true", help="chapter: keep pressing circle (for scenes; in the hall it uses the door)")
    ap.add_argument("--every", type=int, default=180, help="chapter: frames between shots")
    a = ap.parse_args()
    if a.lang == "es-419" and "--rom" not in sys.argv:
        a.rom = "build/tow_rm2_es419.iso"
    if a.what == "chapter" and a.n is None:
        ap.error("chapter needs a number")
    name = "room" if a.what == "room" else f"ch{a.n:02d}"
    target = Path(a.rom).stem
    suffix = f"/es-419/{target}" if a.lang == "es-419" or target.endswith("_es419") else ""
    out = ROOT / (a.out or f"work/qa{suffix}/warp/{name}")
    state = ROOT / (a.state or f"work/states{suffix}/debugroom.ppst")
    state.parent.mkdir(parents=True, exist_ok=True)
    d = Driver(ROOT / a.rom, out, state=None if a.what == "room" else str(state))
    try:
        if a.what == "room":
            to_new_game(d)
            old = to_debug_room(d)
            d.shot()
            d.run.save_state(str(state))
            state.with_suffix(".json").write_text(json.dumps(old), encoding="utf-8")
        else:
            choose_chapter(d, a.n, json.loads(state.with_suffix(".json").read_text(encoding="utf-8")))
            d.every, end = a.every, d.f + a.frames
            while d.f < end:
                d.tap("circle", 55) if a.press else d.step(60)
            d.run.save_state(str(out / "end.ppst"))
    finally:
        d.run.close()
        if d.shots:
            subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "sheet.py"), *d.shots, "--out", str(out / "sheet.png")])


if __name__ == "__main__":
    main()
