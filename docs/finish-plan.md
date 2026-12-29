# Historical finish plan (phases 6-9)

This plan predates publication. The user approved both final 1.0 releases.
See the [English release](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/releases/tag/v1.0-en) and [Spanish release](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/releases/tag/v1.0-es-419).

## A. Close Phase 6 (translation)

1. **Reviewer pass** over the remaining batches (`b001`-`b216`; `b001` and `b050` are already approved).
   - `tools/batches.py pairs` writes bounded review packs (`work/review/packNN.txt`, about 4-6 batches each).
   - Read-only reviewer subagents (brief: `.agents/skills/translate-retro-game/assets/reviewer-brief.md`) read each
     pack, report Critical/Important findings, and write `work/review/packNN_fix.tsv` (`id<TAB>English`) for them.
   - Main loop applies fixes with `tools/batches.py fix`, re-checks the affected batches, commits. Minors go to
     `docs/polish.md`.
2. **Glossary / terms pass**: `batches.py terms`, reviewer `NEW TERM` reports; add recurring names/terms and family rules
   to `glossary.md`.
3. **Story pass**
   - Extend `docs/synopsis.md` with chapter sections + `scripts:` globs so narrative text (story, skits, sidequests,
     gameshow, NPC/map talk, quest recaps) is in story-order chapters of manageable size (system/menu strings stay in the
     per-batch reviewer pass and QA).
   - `batches.py chapters` + `qa_gate.py init work/qa/story/manifest.tsv work/qa/story/chapters --glob "*.txt"`.
   - Dispatch story reviewers (brief: `.agents/skills/translate-retro-game/assets/story-reviewer-brief.md`) in parallel;
     record verdicts with `qa_gate.py verdict`; fix Critical/Important, regenerate chapters and re-review only changed
     chapters until `qa_gate.py check work/qa/story/manifest.tsv work/qa/story/verdicts` is 0.
4. **Remaining graphics / survey rows**: done for common/hex_help/telop/gv1/gv2/mercenary; cutin_003/004 kept as
   illegible handwriting (documented in `docs/re/graphics.md`).
5. **Voiced movie subtitles (D6)** for `ev0012`, `ev0013`, `ev0709`, `ev2811`, `ev3002`, `ev3003`.
   - Use the existing Whisper transcriptions (`work/movie/s*.json`) as the draft; correct names/timings against the
     glossary and voice table; produce timed translator-ready lines.
   - Render subtitles (white with dark outline, bottom-centre, <=2 lines) and re-insert into each `.pmf` preserving the
     PSMF/PES layout (`docs/re/graphics.md`; platform-psp notes). Verify in PPSSPP at each spoken line.
6. Update Phase 6 check in `docs/status.json` to cover `batches.py lint`, the story gate, and any gfx/subtitle check;
   mark `passes: true` only when all pass.

## B. Phase 7 (insert, fit, check)

- Keep `tools/check.py` as the one-command check: identity, text roundtrip, widths, lint, tests; add gfx verification
  (all `gfx/` PNGs encode into their discs) and a control-code check.
- Finish every open line in `docs/polish.md`: fix minor reviewer notes via `batches.py fix`/visual fixes; waive only
  with a recorded reason (`- [x] waived: ...`).
- Run `tools/romdiff.py`-style allowed-range check against the original ISO.
- Build `build/tow_rm2_en.iso`, run smoke; update Phase 7 check in `docs/status.json` and mark passed.

## C. Phase 8 (QA in the emulator)

- Cold-boot `jump.py setup --rom build/tow_rm2_en.iso`; `jump.py regen --rom build/tow_rm2_en.iso` (64 scenes).
- Produce contact sheets + dialogue text-box crops at `--zoom 2`; `qa_gate.py init`/`todo`/`check` with visual-QA
  verdicts. Check choice/centred boxes (`inkbox.py`); stress saves/menus; text coverage (`textcover.py` adapted for PSP).
- Cold-boot shots for every graphics row (title menu headers, puzzle help, telop, GV banners, mercenary card) and for
  each movie subtitle; fix anything missed, re-tour/re-review, keep `qa_gate.py check` at 0.
- Record all QA evidence/screenshots and update Phase 8 check/status.

## D. Phase 9 (release)

- Write `tools/release.py` adapted from the skill asset: build, tests, smoke, EUC-JP `jp_left` scan, story + QA gates,
  polish ticked, 4 screenshots in `docs/screenshots/`, README placeholders filled (base ISO SHA-1/MD5, PPSSPP-only note
  unless a PSP is available), xdelta3 patch re-applied and compared, `patchaudit.py` clean, zip = patch + README only.
- Run agent playtest of every story chapter on the release candidate; fix or rule every report in `docs/bugs.md`.
- Re-tour scoped scenes until `qa_gate.py scope` is empty.
- **Stop for the user's D7 release approval** after the candidate and checks are complete, then produce/publish the release
  if approved.

## Order / state to keep current
`docs/status.md` and `docs/status.json` updated after each milestone; commits after each completed sub-step. Work files
under `work/` (gitignored) hold review packs, story chapters, QA shots and verdicts.
