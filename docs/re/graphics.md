# Graphics

## `.ppt` texture (verified: 3,103 unique textures decode, spot-checked by eye). Code: `tools/ppt.py`
u16 buffer width/height at 0x04, u8 format at 0x08 (0/1/2 = 16-bit, 3 = 32-bit, 5 = 8-bit palette), u16 image
width/height at 0x0C, u32 palette offset at 0x18 (colours start 16 bytes later, and may be fewer than 256),
pixels from 0x20, swizzled in 16x8-byte blocks. `tools/ppt.py` decodes and re-encodes (`encode(img, orig)`); `tools/gfx.py`
redraws the survey images into `gfx/`; `tools/build.py` writes every copy back through `disc.rebuild` (common.ppt inside
BOOT.BIN's embedded EZBIND is patched before signing).

## Images containing Japanese
| Image | Where | Text | Plan |
|---|---|---|---|
| `common.ppt` 256x256 | EZBIND at 0x332874 in BOOT.BIN | 14 menu headers: monster book, smithing, status, clothing, tactics/formation, artes, tools, cooking, equipment, synopsis, options, items, quests, guidebook | redraw |
| `hex_help_0`, `hex_help_1` | `puzzle/hex_help.arc` | Puzzle instructions | redraw |
| `telop1.ppt` | `facechat/ev0807.arc` | "Meanwhile" card | redraw |
| `gv1.ppt`, `gv2.ppt` | `facechat/gv*.arc` | "Tales of Golden Victory" banner | redraw |
| `mercenary_bg14.ppt` | `common/network.arc` | Same banner, small | redraw |
| `cutin_003`, `cutin_004` | `facechat/ev0606`, `ev0707` | Handwritten scribbles | kept: illegible decorative notes, not dialogue |
| `lisence.ppt` | `title/title.arc` | Artists' copyright line | keep |
| Alfa System logo | `title/title.arc` | Logo | keep |
| `hiougi_ninja_0..8`, `t_07_gokumon_24` and similar | battle, dungeon | Decorative kanji in effects and scenery | keep |

Already English: title menu, battle atlas (`battle/common.bin/common.ppt`), "Now loading", save-side icons.

**Redrawn (2026-12-26):** `gfx/common.png` (14 menu headers), `gfx/hex_help_0/1.png`, `gfx/telop1.png` (five copies:
ev0807, ev1112_1, ev1709, ev2011, ev2108_1), `gfx/gv1.png` (four copies: gv0102, gv0206, gv0306, gv0507),
`gfx/gv2.png`, `gfx/mercenary_bg14.png`; `cutin_003/004` kept as illegible handwriting.

**Limits of this survey:** contact sheets were read at thumbnail size. Not viewed: 299 of the 659 character-costume
textures, all face/eye/mouth frames, `model/` and `pc_wear/` (3D skins), and the save icons (PNG).
XMB `ICON0.PNG` / `PIC1.PNG` also still need a look. The screen tour in phase 8 is the backstop.
Copies: the build must replace every copy of an image, not just the one listed.

## Movies

The original private_stream_2 packet (0xBF) at each GOP stores four big-endian
sector offsets at payload +2, relative to the index pack. They point to the
sectors containing the ends of the first four frames. Unused slots are FFFF.
The frame count at +16 precedes one big-endian word per frame at +18
(0x800000 OR the AVC access unit length). The old mux left these values stale.
For example, ev0012's first frame was 47,212 bytes but its index still said 58,555.

pmf_sub.py keeps each GOP and timestamp interval within its original byte
budget, pads the AVC stream and rebuilds the index. A timestamp can occur
partway through the preceding frame. romdiff.py checks the index and rejects
changes to sound, PES headers and pack locations. For a control with all 13 PMFs
intact, run `python -X utf8 tools/build.py --original-movies` (add
`--lang es-419` for `build/tow_rm2_es419_original_movies.iso`) to produce
`build/tow_rm2_en_original_movies.iso`.

On a real PSP the index repair alone played about one second of the airship
movie before gameplay resumed. The tester confirmed playback with the second
encode, which uses one reference frame, disables weighted prediction, emits
picture timing and uses trailing zeros instead of filler NALs. These changes
were tested together on the English build. The other five subtitled movies still
need hardware QA, including the Spanish versions.

13 `.pmf`, 480x272, about 14 minutes in total. Eight frames from each show no text except the title logo.
`tools/pmf_audio.py` extracts the sound (ATRAC3+); `tools/movie_speech.py` runs Whisper large-v3-turbo and a separate
voice detector on it (2026-12-26). Control: four samples made from the game's own voice clips, two of them mixed over
movie music, were all detected and transcribed. Nobody has listened to the movies yet.

| Movie | Length | Sound | Source for subtitles |
|---|---|---|---|
| `ev0012` | 58 s | speech: ship battle | Whisper draft, no script in the game |
| `ev0013` | 128 s | speech: the Descender picture book | Whisper draft, no script in the game |
| `ev0709` | 45 s | speech: Panille on the lost village | Whisper draft, no script in the game |
| `ev2811` | 31 s | speech: villain's monologue | Whisper draft, no script in the game |
| `ev3002` | 193 s | speech: ending | `facechat/ev3002.arc` has the lines |
| `ev3003` | 204 s | speech: epilogue | `facechat/ev3003.arc` has the lines |
| `title` | 95 s | opening song with Japanese lyrics | none: left as is (D10) |
| `ev0000`, `ev0403`, `ev0903`, `ev1209`, `ev2809` | 11-23 s | none detected | none needed |
| `ev2911` | 15 s | none, but 0.8 s flagged at the start; probably a sound effect | listen once |

- Whisper mishears names and gets start times wrong; take timing from the voice detector and check names in the glossary.
- Its "ご視聴ありがとうございました" is a false alarm over music, not speech.
- Not checked: whether the game already shows the `ev3002`/`ev3003` lines over the movie.
- Transcripts: `work/movie/s*.json` (gitignored; rebuild with the two tools).
- Setup: `python -m venv tools/whisper/venv`, `pip install faster-whisper` (1.2.1) in it, model
  `large-v3-turbo` through `faster_whisper.download_model` into `tools/whisper/large-v3-turbo` (1.6 GB).
