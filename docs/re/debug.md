# Debug tool: jumping anywhere, and showing any text

Code: `tools/debug/jump.py` (scenes, menus, shops, battles, endings, viewer) on top of `tools/debug/warp.py` (chapters).
Scene list: `tools/debug/scenes.tsv`. Addresses are vaddr; add 0x08804000 for the running game. Data starts at 0x46DE00.
The disc is not changed: everything is done in RAM through the emulator's debugger.

After each build: `jump.py setup` (~40 s, cold boot), then `jump.py regen` (~60 s, 64 scenes, a sheet to look at).

## Proof (2026-12-26, original disc)
- `setup` then `regen`: 64/64 reached. The shots of the first 56 scenes were looked at one by one, the other 8 on the marker disc.
- "Reached" in the script means: the game's own mode, script name, talk call or fighter list says so, and no shot is
  blank. It does not know whether the picture is right: look at the sheet.
- `warp.py chapter N`: all 27 chapters ran without a memory error.

## Ways in (all verified by the run above)
| What | How |
|---|---|
| Top-level modes | main loop at 0xC48 calls table 0x46DE34[mode]; mode at 0x46DE2C, next mode at 0x46DE28. A cold boot can start in any of them: break at 0xC98, set v1 |
| Any script | scene constructor 0x162770, a1 = scene id. Files with no id: write the name at 0x1654B8 (s1 = buffer, v0 = 1) |
| Any ship room | next door used, 0x16D614, a2 = room << 16 \| entrance |
| Talk to anybody | 0x16C980, a2 = character id. 0x11 captain (quests, party, ratings), 0x34 storage, 0x4E arena |
| Shops, class change | instead of 0x16C980 run 0x18AF1C weapons, 0x18AAD0 items, 0x1ED4C4 grade, 0x187E90 class |
| Items, money | call 0x40784(inventory, id 1-412, count); inventory = *0x510F04 + 0x67E4; money is the word before fame |
| Battle | an arena mission; HP in the fighters' status objects, so a win or a loss can be forced |

Modes: 0 boot, 1 title, 2 ship and dungeons (crashes from a cold boot, needs a game), 3 character creation, 4 world map,
5 credits, 6 game clear, 7 EXTRA menu, 10 EX attack. 8 and 9 return at once to the boot sequence; not looked into.

Scene ids -> names (0x153B54): `ev` 440 rows at 0x321258; `gv` 0x320D50; `cv` 0x320D80; `sq` 0x320A68; `facetest_N` =
0x592 + N. 1,358 ids; 181 `facechat` files have no id (guess: unused scenes. They play with the name trick.)

## Text viewer
- Dialogue box: a skit is started and its script replaced in RAM by one holding the lines asked for (sizes at 0x165668,
  data at 0x1656A0). With or without a portrait it is the same box.
- NPC window box: the string pointer is swapped at 0x1F7A1C (a0 window, a1 string).

## The developers' room
The disc still has the script `npc/mapShip_x1.arc`. It puts five characters on the ship's deck (marker 10010):

| Character | Does |
|---|---|
| Anise | sets the starting chapter: 1, 4-24, 26-30 |
| Rubia | settings: voice preload, face cache, NPC placement, free quests, event skip, lift tutorial limits, playthrough 1 / 2+ |
| Suzu, Presea | remove / bring in characters |
| Colette | not tried past her introduction |

The room table 0x3231B0 (0x23 rows {s16 area, s16 room, u32 script name}, area 0x11 = ship) is pointed at "mapShip_x1"
(0x426AD0) in RAM, and put back once a chapter is chosen. The door table is in `dungeon/ship*.arc` (see formats.md).

## Limits
- Emulator trap: a reused memory-stick folder makes new characters invisible after a state load (the emulator finds the
  fonts it unpacked before and opens them another way). `warp.Driver` deletes the folder first. `emu.py` does not: give
  it a new `--out`.
- Dungeons: only the first, from chapter 4. Other dungeons are not tried.
- Crafting lists, monster book, equipment and recipes are empty: nothing fills them yet.
- Crash after a chapter jump, chapter 28 hall -> deck (0x216688): cause unknown, may come from the jump.
- Crash on entering the forest (0x24C524, called from `bst020`), original and marker disc: when that monster is placed,
  its model is sometimes read before its end (from 0x6FC4) is in memory. Changes with timing, so a loading race; whether
  the game, the jump or PPSSPP is to blame is not known. `setup` tries again with other timing. Try it on a PSP.
- Chapters 2, 3 and 25 are not in the developers' menu.
- `--texts` with `go` or `regen` writes every string drawn, with field size and text size, to `texts.json` per scene.
- States hold the code and text of the build they were made on: run `setup --rom X` before `regen --rom X`.
- With four emulators at once, one now and then fails with "debugger port never opened"; run that scene again.
