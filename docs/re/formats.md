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
  Records hold pool-relative u32 offsets at 2-byte-aligned positions; all 2,008 strings are accounted for.

## Executable
- `EBOOT.BIN` decrypts (pyeboot) to exactly `BOOT.BIN` (verified: 0 bytes differ). Re-signed builds boot in PPSSPP.
- Relocatable ELF: file offset 0xC0 = vaddr 0; second segment is vaddr 0x46DE00 at file 0x46DEC0.
  Relocations at file 0x4AA070, size 0x1A01B8, 8 bytes each.
- Text lies in about 0x3F0000-0x440000: about 11,000 strings. 18,496 `R_MIPS_32` relocations point into that range at
  13,079 addresses, so tables can be repointed. `lui`/`addiu` references are not counted yet.
- 0x332874: an EZBIND with the menu graphics, see graphics.md.
- `puzzle.prx` has a few menu strings. `battle_prx/*.prx` hits looked like code read as text; not checked one by one.
- `dungeon/*.arc` `.bin` members hold the exits: 0x38-byte records from 0x10, u32 label offset (from the file start) at
  +0x00, destination (room << 16 | entrance) at +0x18, room it stands in at +0x35. Strings are packed at the end of the
  file, next to archive names such as `DGadgetArchive/...` that must stay. Verified on the ship; other dungeons only
  for the label offset.

## Font (verified in PPSSPP: work/qa/font)
Text goes through Sony's libfont. ASCII is drawn proportionally with no code change: 26 narrow and wide test letters
spaced correctly in the NOTICE box, and the box advanced normally.

**Risk:** PPSSPP uses its own stand-in for the PSP system font, so glyph widths on a real PSP may differ slightly.
Leave a margin in width limits, and include wide lines in the hardware test.
