# Radiant Mythology 2: Japanese to English plan

Follows the `translate-retro-game` skill (9 phases, each with a check that must pass).
The original ISO is never modified. Every build goes to a separate file.

## Base image

- `iso/Tales of the World Radiant Mythology 2 (JPN).iso`, 1,066,598,400 bytes
- Disc ID ULJS00175, disc version 1.01
- SHA-1 `02ca9a344c7e76d080bc110aaad9447248bbf220`
- MD5 `d9d7e0b0c0362a365f08e68163265a77`

## What the disc looks like

### Verified by decoding this ISO

- **Encoding:** EUC-JP, NUL-terminated. Not Shift-JIS, so the skill's Shift-JIS scans find nothing here.
- **Archives:** `EZBIND` + gzip, sometimes nested. All of them unpacked without errors.
  Header: count at 0x08, alignment at 0x0C, then 16-byte entries from 0x10
  (name offset, size, data offset, hash). The hash function is unknown.
- **Scene scripts (`.scr`):** magic `FaceChat`, then u16 command count, string count and command size in words.
  A u16 string-offset table follows the commands, then the text.
  All 1,653 files rebuilt byte for byte from parsed strings, and all text decoded.
- **Script boxes:** 1 to 3 lines in the original, at most 25 characters per line.
- **String limit:** offsets are 16-bit (64 KB per scene). The largest Japanese scene uses 19.5 KB, so there is room.
- **Executable:** `BOOT.BIN` is a plain, relocatable ELF. `EBOOT.BIN` is encrypted.
- **Textures (`.ppt`):** swizzled 32-bit or 8-bit paletted. A sample from the menus decoded correctly.
  The title menu is already in English; the puzzle help pages have Japanese drawn into them.

### Settled since the plan was written

- **Font:** English already draws with proper letter spacing. No font patch needed.
- **Executable:** `EBOOT.BIN` decrypts to exactly `BOOT.BIN`; an edited, re-signed copy boots.
- **Archive hash:** made from the file name only, so edited files need no change.
- **Images:** 7 images to redraw, listed in `docs/re/graphics.md`.

### Not yet known

- Script commands: who is speaking, voice clips, choices.
- How `qdata.bin` refers to about 700 of its 2,000 strings, and the dungeon label layout.
- Real pixel limits of each text box.
- Whether the 13 movies (14 minutes) contain speech.

## Amount of text

| Source | Strings | Japanese characters | Content |
|---|---|---|---|
| `facechat`, `npc` scripts | 19,432 (15,612 unique) | about 500,000 (404,000 unique) | Story, skits, sidequests, NPCs |
| `BOOT.BIN` | about 11,000 | about 105,000 | Items, artes, enemies, menus, system messages |
| `quest/` | about 2,900 | about 99,000 | Quest text, guidebook, summaries |
| `dungeon/`, `puzzle.prx` | a few hundred real strings | small | Exits, room names, puzzle menus |

Script figures come from parsed files. The others come from a pattern scan and will shift a little.
There are also 6,755 voice clips under `na/`; which ones have no on-screen text is still to be checked.

## Prior work

Search results show an English patch credited to figordo4 and tagged MTL (machine translated), with a player
reporting a freeze. Its page could not be opened, so none of this is confirmed.
Plan: translate from the Japanese independently, and do not copy that patch's text.

## Phases

| # | Work for this game | Done when |
|---|---|---|
| 0. Setup | Git repo, build/check commands, PPSSPP, xdelta3, ffmpeg, pyeboot. ISO kept out of git. | Skill's `doctor.py` passes |
| 1. Recon | Settle the unknowns above. Decode every texture and list all that contain Japanese. | Formats and graphics list written in `docs/re/` |
| 2. Debug tool | Jump to any scene, menu, quest or ending from a cold boot. | Every listed scene reached with a screenshot |
| 3. Identity build | Unpack and repack archives, scripts and ISO with no edits. | Output is identical to the original |
| 4. Extract | One JSON file per scene or table, Japanese beside English, duplicates linked. | Round trip exact, no unexplained gaps |
| 5. Font and box test | Put a marker line in every string. Fix letter spacing. Measure every box. | Every text group has a measured limit |
| 6. Translate | Pilot, then names/items/artes, then story, skits, sidequests/NPCs, quests, system text. Redraw images alongside. | Automated checks clean, every chapter reviewed in story order |
| 7. Insert and fit | Rebuild everything, re-sign the EBOOT, fix overflow. | One-command check passes |
| 8. QA | Tour every scene and menu in PPSSPP, look for overflow and leftover Japanese. | All screenshots reviewed, all text covered |
| 9. Release | xdelta patch + README only, no game data. | Patch re-applies to the original and matches the build |

### Order matters in three places

1. **Prove one line first.** Early in phase 5, change one line of dialogue and one executable string and boot it.
   This tests the archive hash, the font and EBOOT signing before the large work starts.
2. **Pilot before bulk.** Translate the opening scenes, insert them, and have you approve the voice in-game.
3. **Names before dialogue.** Items, artes and names appear everywhere, so they are locked first.

## Main risks

| Risk | Response |
|---|---|
| PSP font slightly wider than the emulator's | Keep a width margin; test on hardware |
| English longer than the box | Widen boxes or add pages before shortening text |
| Executable strings outgrow their slots | Move them to new space and repoint them through the ELF's relocations |
| Inconsistent names over 15,000+ lines | Enforced glossary, checked automatically on every batch |
| Works in PPSSPP but not on a PSP | Signed EBOOT and no emulator-only features; needs a hardware test by someone who has one |

## Proposed defaults

- **Names and artes:** official English Tales names, including those from the first Radiant Mythology where they
  recur. Hepburn romanization only when no official name exists.
- **Name order and honorifics:** Western order; honorifics dropped, with the tone carried by the wording.
- **Jokes:** adapted so they still land.
- **Terms:** written in full, no abbreviations.
- **Images:** all Japanese drawn into images is redrawn, except company logos and copyright lines.
- **Movies:** English subtitles wherever there is speech.
- **Credits:** staff names in English letters.
- **Approvals:** you approve the pilot and the release; everything else runs through its checks.
