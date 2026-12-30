# Bugs and playtest record

## Post-RC1 targeted checks

- [x] Guidebook (71c79ddc). Fixed truncated pages by updating the visible row count and wrapping long lines. Checked all 186 entries (12 rows maximum) and verified Key Items, mercenaries and mystic artes in PPSSPP.
- [x] Visual regression (71c79ddc). Reached all 67 scenes. All 95 sheets passed without waivers. Reviewed the four changed sheets covering the guide, Monster Book and recipe notice.

- [x] The invitation check at EBOOT offset `0x191e84` accepts a level gap below 11. PPSSPP returned allow for +9 and +10 and reject for +11 with controlled inputs. Corrected `sq009_09_033.004` and checked the rendered dialogue. No network recruitment was attempted.
- [x] Matched guide headings to Key Items and Check Standing. The reported Wood Blade stall did not recur at the 60-frame confirmation or after cold-loading an in-game save. The comparison, removal, re-equipping and storage deposit worked.
- [x] The updated build loaded an RC1 save and changed decks. Sampled combat, inventory and synopsis on RC1. All six movies decoded with original frame counts and identical audio frames. Sampled subtitles fit. This was not a full playthrough or a human audio review.

## Known issues (ruled)
- [x] ruled: crash after jumping from the developers' chapter menu to chapter 28 and walking from the hall to
      the deck (`0x216688`): a debug-tool warp path, not seen in normal chapter progression; recorded in
      `docs/re/debug.md`.
- [x] ruled: rare loading-race crash entering the forest with monster `bst020` (`0x24C524`): happens on the
      original disc under emulation too and depends on timing; `jump.py setup` retries it. Not a translation
      change.
- [x] ruled: 1.0 was tested in PPSSPP only; for 1.1 a PSP tester confirmed the airship cinematic plays. The
      other five subtitled movies still need hardware confirmation (noted in README).

## QA evidence
- [x] Story pass: all 46 chapters reviewed in story order; every chapter has a current `ok` verdict
      (`work/qa/story/verdicts`, 46/46) and all Critical/Important findings were fixed and re-reviewed.
- [x] Visual QA passed for 92 sheets including 15 pixel-identical carries. The X icon covered the end of
      Confirm in the arena and both battle results. Rechecked all three with OK. Triangle opens the dungeon
      field menu after loading. Monster List remains on the library button because Monster Book needs 135
      width units and the button allows 130. The title graphic reads Monster Book.
- [x] The 64-scene marker tour logged 689 distinct script IDs. The other 31,329 have waivers in
      `docs/text_unshown.tsv`. The coverage gate does not establish that these were displayed in play.
- [x] Movie subtitles: all six voiced movies rendered and remuxed; sampled frames reviewed in QA
      (`work/qa/tour/movies/`).
- [x] Emulator smoke passes (`tools/smoke.py build/tow_rm2_en.iso`) and `tools/jp_left.py` finds 0 Japanese
      strings left.
- [x] Repeated `work/chapter_smoke.py` on the 1.0 candidate (SHA-1 `fa4032ebee6154f20a1fca90f50c7ed418fc5846`).
      All 27 debug-menu chapter starts completed the scripted 300-frame run. This samples chapter openings
      and does not establish full playthrough coverage.
