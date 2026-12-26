# Graphics

## `.ppt` texture (verified: 3,103 unique textures decode, spot-checked by eye). Code: `tools/ppt.py`
u16 buffer width/height at 0x04, u8 format at 0x08 (0/1/2 = 16-bit, 3 = 32-bit, 5 = 8-bit palette), u16 image
width/height at 0x0C, u32 palette offset at 0x18 (colours start 16 bytes later, and may be fewer than 256),
pixels from 0x20, swizzled in 16x8-byte blocks. The encoder is not written yet.

## Images containing Japanese
| Image | Where | Text | Plan |
|---|---|---|---|
| `common.ppt` 256x256 | EZBIND at 0x332874 in BOOT.BIN | 14 menu headers: monster book, smithing, status, clothing, tactics/formation, artes, tools, cooking, equipment, synopsis, options, items, quests, guidebook | redraw |
| `hex_help_0`, `hex_help_1` | `puzzle/hex_help.arc` | Puzzle instructions | redraw |
| `telop1.ppt` | `facechat/ev0807.arc` | "Meanwhile" card | redraw |
| `gv1.ppt`, `gv2.ppt` | `facechat/gv*.arc` | "Tales of Golden Victory" banner | redraw |
| `mercenary_bg14.ppt` | `common/network.arc` | Same banner, small | redraw |
| `cutin_003`, `cutin_004` | `facechat/ev0606`, `ev0707` | Handwritten scribbles | ask at graphics stage |
| `lisence.ppt` | `title/title.arc` | Artists' copyright line | keep |
| Alfa System logo | `title/title.arc` | Logo | keep |
| `hiougi_ninja_0..8`, `t_07_gokumon_24` and similar | battle, dungeon | Decorative kanji in effects and scenery | keep |

Already English: title menu, battle atlas (`battle/common.bin/common.ppt`), "Now loading", save-side icons.

**Limits of this survey:** contact sheets were read at thumbnail size. Not viewed: 299 of the 659 character-costume
textures, all face/eye/mouth frames, `model/` and `pc_wear/` (3D skins), and the save icons (PNG).
XMB `ICON0.PNG` / `PIC1.PNG` also still need a look. The screen tour in phase 8 is the backstop.
Copies: the build must replace every copy of an image, not just the one listed.

## Movies
13 `.pmf`, 480x272, about 14 minutes in total. Eight frames from each show no text except the title logo.
`tools/pmf_audio.py` extracts the sound (ATRAC3+); all 13 decode. Whether they contain speech is still **unknown**:
someone has to listen, or a speech-recognition model has to be downloaded.
