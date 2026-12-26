# Text and containers

Code: `tools/formats.py`. Proof: `tools/check.py` rebuilds all 10,788 archives and 1,653 scripts byte for byte.

## Encoding (verified: all 19,432 script strings decode and re-encode)
EUC-JP, NUL-terminated. Line break is CRLF in scripts, LF in the executable and quest files.
No control codes occur in the scripts (searched for control bytes and for `% $ # @ \ < { [` codes).
The executable has printf-style strings; their conversions must be kept.

## EZBIND archive (verified: identity)
| Offset | Field |
|---|---|
| 0x00 | `EZBIND\0\0` |
| 0x08 | u32 count, u32 alignment (4, 0x40, ...) |
| 0x10 | count x { u32 name offset, u32 size, u32 data offset, u32 name hash } |
| then | names (NUL-terminated), zero pad, each member padded to the alignment |

- Hash: `h = h*37 + signed char` over the file name. It is a lookup key, not a checksum: editing data needs no change.
  Flipping the hashes in `title.arc` made the game die on boot, as a failed lookup would.
- Members are usually gzip with the name in the gzip header; archives can nest.

## FaceChat script, `.scr` (verified: identity)
| Offset | Field |
|---|---|
| 0x00 | `FaceChat` |
| 0x08 | u16 command count, u16 string count, u16 command size in 16-bit words, u16 0xFFFF |
| 0x10 | commands |
| then | u16 offset per string, relative to the end of this table; then the text |

- 1 to 3 lines per string in the original. Text limit 64 KB per file; the largest is 19,566 bytes.
- Commands, as u16 words (found by matching arguments to strings; seen to fit, not traced in the code):
  `3e 0 char string` line and its speaker; `72 first last jump jump` choice; `12e string target ffff` menu row;
  `2f1 string` system notice; `4f`/`52` portrait and expression; `7e char marker` put a character on a map;
  `296` play a movie; `2a3` object name. **Guess:** `66 0 char a b c` is the voice clip.
- By use: 18,264 lines, 306 choices, 862 others (408 of those not tied to a command, such as floor names).
- **Not text, never translate:** `Bip01 ...`, `Bone_koshi`, `evobj_NNN`, `NN_object_NN`, `*.ppt`, `*.pmf`.
  Debug-only maps: `facetest_*`, `mapShip_x1`.
- Files: `ev` story, `cv` skits, `sq` sidequests, `gv` game show, `map` NPCs on maps.

## Quest files
- `qsummary.bin`, `qtext.arc/0000.bin` (verified: parsed): { u16 id, u32 offset } rows, an all-FF row, then text.
- `guide.bin` (verified: 186 rows read, titles match): u32 count, rows of 0x20 bytes from 0x20;
  u32 title offset at +0x18, u32 body offset at +0x1C.
- `oldata.bin/epNN.bin`: story recap per chapter, plain text (seen in ep00, ep01).
- `qdata.bin`: `VFS\0`, u32 0x10, u32 text pool start (0x14428), u32 file size, records, pool (0x71A0 bytes).
  474 quest records of 76 bytes from 0x14, with pool offsets at +0x00 title, +0x04 category, +0x0E client, +0x12 client
  image name, +0x20 place (0xFFFFFFFF = none). These five fields reach all 2,008 strings.

## Executable
- `EBOOT.BIN` decrypts (pyeboot) to exactly `BOOT.BIN` (verified: 0 bytes differ). Re-signed builds boot in PPSSPP.
- Relocatable ELF: file offset 0xC0 = vaddr 0; second segment is vaddr 0x46DE00 at file 0x46DEC0.
  Relocations at file 0x4AA070, size 0x1A01B8, 8 bytes each.
- Text pool 0x3F03B8-0x436A50 (verified: walked end to end): 13,902 strings, padded to 4 bytes, no gaps; 10,615 hold
  Japanese and every one is referenced: 9,845 by pointers in tables, 776 by code (`tools/elf.py`), 6 by both.
- A code reference is a `lui` and the nearest low half on the same register. Pairing by table order alone gives false hits.
- 20 strings are copied inline by code (digits `０`-`９`, weight classes, `プレイヤー`...): entries with `bytes`.
- New space for longer strings goes after the module's zeroed memory (the last segment grows).
- Speaker names: table at 0x49236C, { u32 name, u32 } by character id, 72 rows (0 = none, 17 Chat, 49 Kanonno).
- 0x332874: an EZBIND with the menu graphics, see graphics.md.
- `puzzle.prx` and six battle modules (barbatos, daos, dem000, ged000, ptf000, rutee) have text; hits in the other
  modules are float constants read as text (looked through one by one).
- `dungeon/*.arc` `.bin` members hold the exits: 0x38-byte records from 0x10, u32 label offset (from the file start) at
  +0x00, destination (room << 16 | entrance) at +0x18, room it stands in at +0x35. Strings are packed at the end of the
  file, next to archive names such as `DGadgetArchive/...` that must stay. Verified on the ship; other dungeons only
  for the label offset.

## Where the game finds its files
`module/libfile.prx` holds 10,806 rows { u32 name hash, u32 sector, u32 size } from file offset 644, sorted by hash. The
game opens files through it, never through the disc's directory. A file that moves must be updated there, or it loads as
zeros. `tools/disc.py` does that and `verify()` compares table and directory after each build. Not in the table: EBOOT,
BOOT, PARAM.SFO, ICON0, PIC1, browser.prx, the UPDATE files. (The message of commit 65ffd0c blames a size limit on
ship1.arc for a crash; the real cause was this table.)

## Codes in the text
- Quests: `$S $D $M $I $N $C $f $g $h $T $H $P $R` are filled in by the game. `$p` in qtext is a page break.
- `#`: line break in the arena texts (from the data, not seen in the game). `○○`: the player's name.
- Menus: C formats (`%s %d %x %02d %4d %2d %3.2f`). `%` in dialogue is also read as a format: never write one there.
- `￥` is drawn as a heart, `￣` as nothing. EUC-JP has no em dash: use `―` (U+2015).

## Character widths
The game spaces letters with its own table, not the font's: 473 rows { u16 character, u8, u8 width } at vaddr 0x4A8B4C.
One unit is 1/20 of the text size (378 units at size 14 = 265 pixels, measured). The original draws nothing narrower than
8 units, which spreads i and l; `patch()` in `tools/build.py` lowers that to 6 and keeps spaces at 8. Dialogue wraps in
the middle of a word past 380 units, and the line break counts too: a line of 372 units or more that is not the last
gets an empty row after it, so the top row of a full box is lost (369 is fine; both measured); other fields cut off at their texture's edge. `tools/fit.py` has the arithmetic,
`docs/boxes.tsv` the limit of every box with a shot.

## Font (verified in PPSSPP: work/qa/font)
Text goes through Sony's libfont. ASCII is drawn proportionally with no code change: 26 narrow and wide test letters
spaced correctly in the NOTICE box, and the box advanced normally.

**Risk:** PPSSPP uses its own stand-in for the PSP system font, so glyph widths on a real PSP may differ slightly.
Leave a margin in width limits, and include wide lines in the hardware test.
