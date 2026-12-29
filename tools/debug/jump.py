"""Jump to any scene, menu, shop, battle or ending, and show any text in the game's own boxes. See docs/re/debug.md.

    python -X utf8 tools/debug/jump.py setup [--rom ISO]        after each build (~1 min): makes the states below
    python -X utf8 tools/debug/jump.py list                     names in scenes.tsv
    python -X utf8 tools/debug/jump.py go NAME [...]            rows of scenes.tsv, e.g. shop_weapon battle_win credits
    python -X utf8 tools/debug/jump.py scene ev1408 [--pages 8] any facechat script, with or without an id
    python -X utf8 tools/debug/jump.py view "text" [...]        dialogue box; \\n = new line; --window = NPC window box
    python -X utf8 tools/debug/jump.py regen                    every row of scenes.tsv, exit 1 if one is not reached

The disc image is not changed: everything is done in RAM through the emulator's debugger. Output: work/qa/jump/NAME/."""
import argparse
import json
import struct
import subprocess
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
import warp  # noqa: E402
from warp import BASE, ROOT, psp  # noqa: E402

import formats  # noqa: E402  (tools/ is on the path through warp)
import spanish

STATES = ROOT / "work/states"
OUT = ROOT / "work/qa/jump"
TSV = ROOT / "tools/debug/scenes.tsv"
JOBS = 4
TEXTS = "--texts" in sys.argv   # also write NAME/texts.json: each string drawn, [texture width, height, size]

# --- addresses, relative to the load address
DATA = 0x46DE00
MODE, MODE_AT = DATA + 0x2C, 0xC98          # current game mode; the main loop's table lookup, v1 = mode
GAME = DATA + 0xA3104                       # pointer to the save data object
INVENTORY = 0x67E4                          # inventory inside it
TICK = 0x2C1320                             # getter called all the time: a safe place to borrow the CPU
ADD_ITEM, ITEMS = 0x40784, 412              # (inventory, item id, count)
RET = 0x427924                              # where borrowed calls return to
SCENE_NEW = 0x162770                        # scene object constructor, a1 = scene id
SCENE_NAMED = 0x1654B8                      # after id -> name: s1 = name buffer, v0 = found
SCENE_ALLOC, SCENE_READ = 0x165668, 0x1656A0  # a0 = script size; script loaded at *(s3 + 0xf0)
TALK = 0x16C980                             # talk to somebody, a2 = character id
WINDOW_TEXT = 0x1F7A1C                      # (window, string)
DRAW_TEXT = 0x25C60C                        # s2 = text object (string +0x78, size +0x80), s1 = its texture (width +0xC)
SCRATCH = 0x00013000                     # scratchpad RAM, for the window viewer's string
SERVICES = {"weapon": 0x18AF1C, "item": 0x18AAD0, "grade": 0x1ED4C4,
            "class": 0x187E90}   # called instead of TALK


def default_rom():
    return (ROOT / "rom.sha1").read_text(encoding="utf-8").split(None, 1)[1].strip()


class Jump(warp.Driver):
    """Driver whose step() also runs hooks: {address relative to BASE: function()}."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.hooks, self.hits = {}, []

    def hook(self, addr, fn):
        self.hooks[addr] = fn
        self.run.ws.call("cpu.breakpoint.add", address=BASE + addr, enabled=True)

    def log_texts(self):
        """Note every string the game draws from now on, with the width and height of its texture and its size."""
        self.texts = {}

        def drawn():
            obj, tex = self.reg("s2"), self.reg("s1")
            s = self.read(self.word(obj + 0x78), 400).split(b"\0")[0]
            self.texts[spanish.decode(s, "replace")] = (*struct.unpack("<HH", self.read(tex + 0xC, 4)),
                                                         self.word(obj + 0x80))
        self.hook(DRAW_TEXT, drawn)

    def unhook(self, addr):
        del self.hooks[addr]
        self.run.ws.call("cpu.breakpoint.remove", address=BASE + addr)

    def reg(self, name, value=None):
        if value is None:
            return self.run.ws.call("cpu.getReg", name=name)["uintValue"]
        self.run.ws.call("cpu.setReg", name=name, value=value & 0xFFFFFFFF)

    def word(self, addr):
        return struct.unpack("<I", self.read(addr, 4))[0]

    def step(self, frames, keys=()):
        if not self.hooks:
            return super().step(frames, keys)
        ws, self_end = self.run.ws, self.f + frames
        self.run.press(set(keys))
        until = self.run.base + round(self_end * psp.FRAME_US)
        while True:
            st = ws.call("cpu.status")
            if st["us"] >= until - 100:
                break
            pc = st.get("pc", 0) - BASE
            if st["stepping"] and pc in self.hooks:
                self.hits.append(pc)
                self.hooks[pc]()
            ws.call("cpu.runUntilTime", us=until)
            self.run.wait_stop(until)
        self.f = self_end

    def route(self, text):
        """`circle` = tap and wait 60 frames, `down*3`, `circle:200` = longer wait, `.90` = wait, `!` = screenshot."""
        for tok in text.split():
            if tok == "!":
                self.shot()
            elif tok[0] == ".":
                self.step(int(tok[1:]))
            else:
                tok, _, wait = tok.partition(":")
                key, _, n = tok.partition("*")
                for _ in range(int(n or 1)):
                    self.tap(key, int(wait or 60))

    # --- borrow the CPU
    def _stop_at(self, addr):
        ws = self.run.ws
        ws.call("cpu.breakpoint.add", address=BASE + addr, enabled=True)
        for _ in range(100):
            t = ws.call("cpu.status")["us"] + 100000
            ws.call("cpu.runUntilTime", us=t)
            self.run.wait_stop(t)
            if ws.call("cpu.status").get("pc") == BASE + addr:
                break
        else:
            raise SystemExit(f"{addr:#x} was never reached")
        ws.call("cpu.breakpoint.remove", address=BASE + addr)

    def calls(self, todo):
        """Run game functions [(address, args...)] between two instructions, then carry on as if nothing happened."""
        ws = self.run.ws
        self._stop_at(TICK)
        gpr = next(c for c in ws.call("cpu.getAllRegs")["categories"] if c["name"] == "GPR")
        saved = dict(zip(gpr["registerNames"], gpr["uintValues"]))
        for fn, *args in todo:
            for name, value in zip(("a0", "a1", "a2", "a3"), args):
                self.reg(name, value)
            self.reg("ra", BASE + RET)
            self.reg("pc", BASE + fn)
            self._stop_at(RET)
        for name, value in saved.items():
            if name != "zero":
                self.reg(name, value)
        self.f = round((ws.call("cpu.status")["us"] - self.run.base) / psp.FRAME_US) + 1

    def stock(self):
        """Five of every item, and money."""
        game = self.word(BASE + GAME)
        self.calls([(ADD_ITEM, game + INVENTORY, i, 5) for i in range(1, ITEMS + 1)])
        self.write(game + self.money_offset(game), struct.pack("<i", 999999))

    def money_offset(self, game):
        """Money is the word before fame, which the chapter jump sets to 9999, 1, 6."""
        at = self.read(game, 0x20000).find(struct.pack("<3i", 9999, 1, 6))
        assert at > 0, "fame not found: use a state made by the chapter jump"
        return at - 4

    # --- battle
    def fighters(self):
        """[(address of max HP, is enemy, max HP, HP)]: status objects hold a pointer to their own start."""
        lo, m = 0x08D80000, self.read(0x08D80000, 0x200000)
        out = []
        for i in range(0x198, len(m) - 24, 4):
            if struct.unpack_from("<I", m, i - 16)[0] == lo + i - 0x198:
                zero, team, _, top, top2, hp = struct.unpack_from("<i2H3i", m, i - 8)
                if zero == 0 and 0 < team < 32 and 10 < top == top2 and 0 <= hp <= top:
                    out.append((lo + i, team != 1, top, hp))
        return out


def scene_ids(d):
    """{script name: id}, from the tables in RAM."""
    h = lambda a, n: struct.unpack(f"<{n}h", d.read(BASE + a, 2 * n))  # noqa: E731
    ids, ev = {}, h(0x321258, 880)
    for i, n in zip(ev[::2], ev[1::2]):
        ids[f"ev{n // 10:04d}" + (f"_{n % 10}" if n % 10 else "")] = i
    for base, rows, name in ((0x320D50, 4, lambda n, k: f"gv{n:02d}{k:02d}"),
                             (0x320D80, 0x33, lambda n, k: f"cv{n:02d}_{k:02d}"),
                             (0x320A68, 0x3E, lambda n, k: f"sq{n // 100:03d}_{n % 100:02d}_{k:03d}")):
        for r in range(rows):
            lo, hi, n, _ = h(base + 12 * r + 4, 4)
            for i in range(lo, hi + 1):
                ids[name(n, i - lo + 1)] = i
    for i in range(10):
        ids[f"facetest_{i}"] = 0x592 + i
    return ids


def play_scene(d, name):
    """From the ship: SELECT starts a skit; make it start this script instead."""
    sid = scene_ids(d).get(name)

    def new():
        d.reg("a1", sid if sid is not None else 0x592)
        d.unhook(SCENE_NEW)

    def named():
        if sid is None:
            d.write(d.reg("s1"), name.encode() + b"\0")
        d.loaded = d.read(d.reg("s1"), 32).split(b"\0")[0].decode("latin1")
        d.unhook(SCENE_NAMED)
    d.loaded = None
    d.hook(SCENE_NEW, new)
    d.hook(SCENE_NAMED, named)
    d.tap("select", 120)
    assert d.loaded == name, f"loaded {d.loaded}, not {name}"


def viewer_script(lines, speaker):
    words = [5, 0, 0x44, 0x4F, 1, 0, 0, 0, 0x64, 0xFFFF, 0xFFFF, 0x52, 1, 0, 0xFFFF]
    for i in range(len(lines)):
        words += [0x3E, 0, speaker, i]
    words += [0x40, 0x54, 0x48, 8]
    head = b"FaceChat" + struct.pack("<4H", 45, len(lines), len(words), 0xFFFF)
    return formats.build_scr(head + struct.pack(f"<{len(words)}H", *words), lines)


def view_dialogue(d, lines, speaker=1, name=None):
    """Each line in the dialogue box, one shot each. lines: EUC-JP bytes with CR LF."""
    data = viewer_script(lines, speaker)
    d.hook(SCENE_NEW, lambda: d.reg("a1", 0x592))
    d.hook(SCENE_ALLOC, lambda: d.reg("a0", max(d.reg("a0"), len(data) + 64)))
    d.hook(SCENE_READ, lambda: d.write(d.word(d.reg("s3") + 0xF0), data))
    d.step(30)
    d.tap("select", 90)
    assert SCENE_READ in d.hits, "the viewer script was not loaded"
    for a in list(d.hooks):
        d.unhook(a)
    for i, line in enumerate(lines):
        d.step(20)
        d.tap("circle", 14)           # finish typing
        d.shots.append(d.run.shot(f"{name or 'line'}_{i:04d}.png"))
        d.tap("circle", 4)


def view_window(d, lines):
    """Each line in the NPC window box: talk to the person in front, whose text is swapped."""
    for i, line in enumerate(lines):
        d.write(SCRATCH, line.replace(b"\r\n", b"\n") + b"\0")
        d.hook(WINDOW_TEXT, lambda: d.reg("a1", SCRATCH))
        d.step(10)
        for _ in range(3):        # the first press may only close the box that was open
            d.tap("circle", 10)
            if WINDOW_TEXT in d.hits:
                break
        assert WINDOW_TEXT in d.hits, "no window text was drawn"
        d.hits.clear()
        d.step(20 + 2 * len(line))
        d.unhook(WINDOW_TEXT)
        d.shots.append(d.run.shot(f"window_{i:04d}.png"))
        d.tap("circle", 60)


def talk(d, who):
    """Talk to the person in front, but as character `who` (number), or open a service by name."""
    def entry():
        if who in SERVICES:
            d.reg("pc", BASE + SERVICES[who])
        else:
            d.reg("a2", int(who, 0))
        d.unhook(TALK)
    d.hook(TALK, entry)
    for _ in range(4):            # the state may have a box open: close it first
        d.tap("circle", 75)
        if TALK in d.hits:
            break
    assert TALK in d.hits, "nobody to talk to"


def arena_battle(d):
    talk(d, "0x4e")
    for _ in range(12):
        d.tap("circle", 75)
        if any(e for _, e, _, _ in d.fighters()):
            return d.step(60)
    raise AssertionError("no battle started")


def finish_battle(d, win):
    for _ in range(90 if win else 220):     # losing: stand still at 1 HP until the enemies land their hits
        side = d.fighters()
        if not any(e for _, e, _, _ in side) or (not win and not any(hp for _, e, _, hp in side if not e)):
            return
        for at, enemy, top, hp in side:
            d.write(at + 8, struct.pack("<i", min(hp, 1) if enemy == win else top))
        d.tap("circle", 12) if win else d.step(40)
        if not any(hp for _, e, _, hp in side if e == win):
            return
    raise AssertionError("the battle did not end")


def cold_mode(d, mode):
    """Cold boot straight into one of the main loop's modes (the second lookup is the first real one)."""
    seen = []

    def lookup():
        seen.append(1)
        if len(seen) == 2:
            d.write(BASE + MODE, struct.pack("<I", mode))
            d.reg("v1", mode)
            d.unhook(MODE_AT)
    d.hook(MODE_AT, lookup)
    d.step(400)
    assert d.word(BASE + MODE) == mode, f"mode {d.word(BASE + MODE)}, not {mode}"


def room(d, number):
    for _ in range(8):
        if d.step_to(5, number << 16 | 0x5A, ["circle"]) or d.step_to(60, number << 16 | 0x5A):
            return d.step(300)
    raise AssertionError("the door was not used")


def rows():
    out = []
    for n, line in enumerate(TSV.read_text(encoding="utf-8").splitlines(), 1):
        if not line or line.startswith("#"):
            continue
        cols = ["" if c == "-" else c for c in line.split("\t")]
        assert len(cols) == 5, f"{TSV.name}:{n}: {len(cols)} columns, not 5"
        out.append(dict(zip(("name", "kind", "arg", "route", "what"), cols)))
    return out


STATE_OF = {"mode": None, "cold": None,"chapter": "debugroom", "scene": "hall", "room": "hall", "hall": "hall", "talk": "talk",
            "arena": "talk", "win": "talk", "lose": "talk", "view": "hall", "window": "talk", "dungeon": "dungeon"}


def play(row, rom):
    """Run one row. Returns an error text or None."""
    out, state = OUT / row["name"], STATE_OF[row["kind"]]
    if out.is_dir():
        for p in out.glob("*.png"):
            p.unlink()
    d, kind, arg = None, row["kind"], row["arg"]
    try:
        d = Jump(ROOT / rom, out, state=str(STATES / f"{state}.ppst") if state else None)
        if TEXTS:
            d.log_texts()
        if kind == "hall" and arg == "skills":
            # Debug menu: all artes, titles and max crafting levels.
            book = d.word(BASE + GAME) + 0x38
            d.calls([(0x1DD504,)] + [(0xB2D4, book, i) for i in range(1, 41)]
                    + [(0xA050, book, i, 10000) for i in range(4)])
        elif kind == "hall" and arg == "counts":
            d.stock()  # ten, including the five added by setup
        elif kind == "hall" and arg in ("recipes", "recipes_max"):
            # Debug menu "Get all recipes" loop at 0x1DE68C, in this run only.
            book = d.word(BASE + GAME) + 0x38
            d.calls([(0xA1B4, book, i) for i in range(48)])
            if arg == "recipes_max":
                d.calls([(0xA050, book, i, 10000) for i in range(4)])
                d.stock()
        elif kind == "mode":
            cold_mode(d, int(arg))
        elif kind == "chapter":
            warp.choose_chapter(d, int(arg), json.loads((STATES / "debugroom.json").read_text(encoding="utf-8")))
        elif kind == "scene":
            play_scene(d, arg)
        elif kind == "room":
            room(d, int(arg))
        elif kind == "talk":
            talk(d, arg)
        elif kind in ("arena", "win", "lose"):
            arena_battle(d)
            if kind != "arena":
                finish_battle(d, kind == "win")
        elif kind == "view":
            view_dialogue(d, encode([arg]))
        elif kind == "window":
            view_window(d, encode([arg]))
        d.route(row["route"])
        if not d.shots:
            d.shot()
        if TEXTS:
            (out / "texts.json").write_text(json.dumps(d.texts, ensure_ascii=False, indent=0), encoding="utf-8")
        d.run.save_state(str(out / "end.ppst"))
        bad = [Path(p).name for p in d.shots if blank(p)]
        return f"blank shot {bad}" if bad else None
    except (Exception, SystemExit) as e:
        if d and not isinstance(e, AssertionError):
            traceback.print_exc()
        return f"{type(e).__name__}: {e}"
    finally:
        if d:
            d.run.close()
            row["shots"] = [str(p) for p in d.shots]


def blank(path):
    from PIL import Image
    lo, hi = Image.open(path).convert("L").getextrema()
    return hi - lo < 40


def encode(lines):
    return [spanish.encode(s.replace("\\n", "\n").replace("\n", "\r\n")) for s in lines]


def sheet(paths, out):
    if paths:
        subprocess.run([sys.executable, "-X", "utf8", str(Path(warp.SCRIPTS) / "sheet.py"), *paths, "--out", str(out)],
                       stdout=subprocess.DEVNULL, check=True)


def setup(rom):
    """Cold boot -> debug room -> chapter 9 hall (stocked; also next to somebody) and a chapter 4 dungeon."""
    def warp_run(*a):
        subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/debug/warp.py"), *a,
                        "--rom", rom, "--state", str(STATES / "debugroom.ppst"),
                        "--out", str(OUT.parent / "warp" / ("room" if a[0] == "room" else f"ch{int(a[1]):02}"))], check=True,
                       stdout=subprocess.DEVNULL)

    def hall():
        warp_run("chapter", "9")
        d = Jump(ROOT / rom, OUT / "setup_hall", state=str(OUT.parent / "warp/ch09/end.ppst"))
        try:
            d.stock()
            d.step(30)
            d.run.save_state(str(STATES / "hall.ppst"))
            seen = []
            d.hook(TALK, lambda: seen.append(1))
            for _ in range(14):
                d.step(14, ["left"])
                d.step(5)
                d.tap("circle", 20)
                if seen:
                    break
            assert seen, "nobody to talk to in the hall"
            d.unhook(TALK)
            for _ in range(4):
                d.tap("circle", 80)
                d.shot()
            d.tap("cross", 60)
            d.shot()
            d.run.save_state(str(STATES / "talk.ppst"))
        finally:
            d.run.close()

    def dungeon():
        """The forest's monster bst020 is sometimes read before it has finished loading and the game crashes, on the
        original too (docs/re/debug.md): try again with other timing."""
        warp_run("chapter", "4")
        for wait in (200, 207, 213, 221):
            try:
                return enter_dungeon(wait)
            except (EOFError, OSError) as e:
                print(f"dungeon: game crashed on entry (wait {wait}: {type(e).__name__}), trying again")
        raise RuntimeError("the game crashed on entering the dungeon four times")

    def enter_dungeon(wait):
        d = Jump(ROOT / rom, OUT / f"setup_dungeon_{wait}", state=str(OUT.parent / "warp/ch04/end.ppst"))
        d.run.ws.s.settimeout(20)
        try:
            d.route(f"start:90 circle:{wait}")
            seen = set()
            for _ in range(60):           # world map, Chat's lesson, the first dungeon
                d.tap("circle", 55)
                mode = d.word(BASE + MODE)
                seen.add(mode)
                if mode == 2 and 4 in seen:
                    break
            assert mode == 2 and 4 in seen, f"no dungeon: modes {seen}"
            d.route(".400 !")
            d.run.save_state(str(STATES / "dungeon.ppst"))
        finally:
            d.run.close()

    warp_run("room")
    with ThreadPoolExecutor(2) as ex:
        for f in [ex.submit(hall), ex.submit(dungeon)]:
            f.result()


def main():
    global STATES, OUT
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["setup", "list", "go", "scene", "view", "regen"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--rom")
    ap.add_argument("--lang", choices=["en", "es-419"])
    ap.add_argument("--pages", type=int, default=6, help="scene: presses of circle, a shot before each")
    ap.add_argument("--window", action="store_true", help="view: the NPC window box")
    ap.add_argument("--texts", action="store_true", help="also log every string drawn, to NAME/texts.json")
    a = ap.parse_args()
    if a.lang == "es-419" or (a.rom and Path(a.rom).stem.endswith("_es419")):
        a.rom = a.rom or "build/tow_rm2_es419.iso"
        target = Path(a.rom).stem
        STATES = ROOT / "work/states/es-419" / target
        OUT = ROOT / "work/qa/es-419" / target / "jump"
    a.rom = a.rom or default_rom()
    if a.what == "setup":
        return setup(a.rom)
    if a.what == "list":
        for r in rows():
            print(f"{r['name']:18} {r['what']}")
        return
    if a.what == "view":
        d = Jump(ROOT / a.rom, OUT / "view", state=str(STATES / ("talk.ppst" if a.window else "hall.ppst")))
        try:
            (view_window if a.window else view_dialogue)(d, encode(a.args))
        finally:
            d.run.close()
        sheet(d.shots, OUT / "view/sheet.png")
        return print(OUT / "view/sheet.png")
    if a.what == "scene":
        todo = [dict(name=n, kind="scene", arg=n, route=" ".join(["! circle:120"] * a.pages), what="") for n in a.args]
    else:
        todo = [r for r in rows() if a.what == "regen" or r["name"] in a.args]
        missing = set(a.args) - {r["name"] for r in todo}
        if missing:
            ap.error(f"not in scenes.tsv: {sorted(missing)}")
    with ThreadPoolExecutor(JOBS) as ex:
        errors = list(ex.map(lambda r: play(r, a.rom), todo))
    for r, e in zip(todo, errors):
        print(f"{'FAIL' if e else 'ok':4} {r['name']:18} {e or ''}")
    name = "regen" if a.what == "regen" else "last"
    sheet([p for r in todo for p in r.get("shots", [])], OUT / f"{name}.png")
    print(f"{len(todo) - sum(map(bool, errors))}/{len(todo)} reached, sheet {OUT / name}.png")
    sys.exit(any(errors))


if __name__ == "__main__":
    main()
