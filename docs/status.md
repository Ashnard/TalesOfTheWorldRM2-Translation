# Status

- **Phase:** 7 (insert, fit, check), 2026-12-26.
- **Done:**
  - 1: formats, graphics survey, six movies that need subtitles (`docs/re/`).
  - 2: jump tool, 64 scenes, menus, battles and endings, text viewer (`docs/re/debug.md`).
  - 3: whole disc rebuilt byte for byte (`tools/disc.py`).
  - 4: 32,018 entries in `script/`; coverage and replacement tested (`tools/text.py test`).
  - 5: marker disc boots, 64 scenes toured, every box measured (`docs/boxes.tsv`), letter spacing patched.
  - 6: all 32,018 entries translated; reviewer pass packs 01-31 complete (`work/review/packNN_fix.tsv`);
      story pass all 46 chapters reviewed, Critical/Important fixes applied and re-reviewed
      (`work/qa/story/fixes*.tsv`, 46/46 current ok verdicts); textures redrawn (`gfx/`); six movie
      subtitles remuxed (`work/movie/out/`, integrated in `build.py`); credits names checked against published
      romanizations (`work/review/credits_fix.tsv`); `tools/check.py` covers text/fit/lint/identity/media/romdiff.
  - Setup: doctor tests `doctor.py` passes; tests/ run in `tools/check.py`.
  - `tools/jp_left.py` (EUC-JP scan), `tools/textcover.py`, `tools/romdiff.py`, `tools/release.py`
    (configured), `docs/jp_kept.txt` prepared.
- **Next:**
  1. Rebuild `build/tow_rm2_en.iso` with all story/review fixes; run `tools/check.py`, `tools/smoke.py` and
     `tools/romdiff.py`; build the marker disc, run the `--texts` marker tour, generate `docs/text_unshown.tsv`
     and pass `tools/textcover.py`.
  2. Finish remaining polish screen checks in Phase 8 QA (`docs/polish.md` has 2 lines: peers-width labels,
     arena/skit/battle-music screens).
  3. Phase 8 emulator QA: `jump.py setup/regen --rom build/tow_rm2_en.iso`, `work/qa_prep.py` sheets,
     `qa_gate.py init`/`todo`/`check` with visual-QA verdicts; extra sound-test blueprint and movie frames;
     fix/re-tour until `qa_gate.py check` exits 0; verify `textcover.py` exits 0.
  4. Phase 9: README (base hashes, patch instructions, PPSSPP-only note), 4 committed screenshots,
     `docs/bugs.md`/agent playtest notes, run `tools/release.py --version 1.0`; stop for the user's D7
     release approval before publishing.
- **Open bugs:** crash after a jump to chapter 28, hall to deck; loading race with one monster on entering the
  forest, on the original too (`docs/re/debug.md`).
- **Waiting on the user:** nothing.
- **Noted:** inferred boxes for untoured labels in `fit.py` (`_INFERRED`) should be eyeballed in QA;
  cutin_003/004 kept as art; subtitles require rebuilding the six movie PMFs (cached in `work/movie/out/`).
