# Debug tool: jumping to a chapter

Code: `tools/debug/warp.py`. Addresses are vaddr; add 0x08804000 for the running game.

## The developers' room (verified: all five characters talked to, work/qa/talk2)
The disc still has the script `npc/mapShip_x1.arc`. It puts five characters on the ship's deck (marker 10010):

| Character | Does |
|---|---|
| Anise | sets the starting chapter: 1, 4-24, 26-30 |
| Rubia | settings: voice preload, face cache, NPC placement, free quests, event skip, lift tutorial limits, playthrough 1 / 2+ |
| Suzu, Presea | remove / bring in characters |
| Colette | not tried past her introduction |

Each plays an introduction first; talk again for the menu.

## How the tool gets there
- 0x3231B0: 0x23 rows {s16 area, s16 room, u32 script name}. Area 0x11 is the ship. The tool points all 20 ship rows at
  "mapShip_x1" (0x426AD0) in RAM, and puts them back once a chapter is chosen.
- 0x16D614 changes room: a2 = room << 16 | entrance. A breakpoint there swaps the destination of the next door used.
- The door table is in `dungeon/ship*.arc`, `s*_1_0.bin` (see formats.md); 0x1005A is the deck, 0x2005A the hall.

## Proof (2026-12-26, original disc)
- `room`: three boots out of three reached Anise. An earlier version with a fixed number of presses failed one boot in two.
- `chapter N`: all 27 chapters ran without a memory error. 30 starts its first scene at once; the others end in the hall.
  The hall differs between 1, 4 and 5+; from 5 to 29 it looks the same, so the right chapter is not proven there by sight.

## Limits
- Reaches the start of a chapter, not a given scene, battle, menu or ending. No string viewer yet.
- Crash: in chapter 28, going from the hall back to the deck read a null pointer at 0x216688 (runaway memory errors,
  black screen). Cause unknown; may come from the tool and not the game.
- Chapters 2, 3 and 25 are not in the developers' menu.
