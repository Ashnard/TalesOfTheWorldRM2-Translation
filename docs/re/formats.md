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
- Command meanings (speaker, voice clip, choices) are **not mapped yet**. Phase 4 needs the speaker command.
- Files: `ev` story, `cv` skits, `sq` sidequests, `gv` game show, `map` NPCs on maps.

## Quest files
- `qsummary.bin`, `qtext.arc/0000.bin` (verified: parsed): { u16 id, u32 offset } rows, an all-FF row, then text.
- `guide.bin` (verified: 186 rows read, titles match): u32 count, rows of 0x20 bytes from 0x20;
  u32 title offset at +0x18, u32 body offset at +0x1C.
- `oldata.bin/epNN.bin`: story recap per chapter, plain text (seen in ep00, ep01).
- `qdata.bin`: `VFS\0`, u32 0x10, u32 text pool start (0x14428), u32 file size, records, pool. About 2,000 strings.
  **Guess:** records hold pool-relative u32 offsets; that accounts for 1,313 strings, the rest are unexplained.

## Executable
- `EBOOT.BIN` decrypts (pyeboot) to exactly `BOOT.BIN` (verified: 0 bytes differ). Re-signed builds boot in PPSSPP.
- Relocatable ELF: file offset 0xC0 = vaddr 0; second segment is vaddr 0x46DE00 at file 0x46DEC0.
  Relocations at file 0x4AA070, size 0x1A01B8, 8 bytes each.
- Text lies in about 0x3F0000-0x440000: about 11,000 strings. 18,496 `R_MIPS_32` relocations point into that range at
  13,079 addresses, so tables can be repointed. `lui`/`addiu` references are not counted yet.
- 0x332874: an EZBIND with the menu graphics, see graphics.md.
- `puzzle.prx` has a few menu strings. `battle_prx/*.prx` hits looked like code read as text; not checked one by one.
- `dungeon/*.arc` `.bin` members hold short labels (exits, room names). Record layout **not mapped yet**.

## Font (verified in PPSSPP: work/qa/font)
Text goes through Sony's libfont. ASCII is drawn proportionally with no code change: 26 narrow and wide test letters
spaced correctly in the NOTICE box, and the box advanced normally.

**Risk:** PPSSPP uses its own stand-in for the PSP system font, so glyph widths on a real PSP may differ slightly.
Leave a margin in width limits, and include wide lines in the hardware test.
