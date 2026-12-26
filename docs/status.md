# Status

- **Phase:** 6 (bulk translation), 2026-12-26.
- **Done:**
  - 1: formats, graphics survey, six movies that need subtitles (`docs/re/`).
  - 2: jump tool, 64 scenes, menus, battles and endings, text viewer (`docs/re/debug.md`).
  - 3: whole disc rebuilt byte for byte (`tools/disc.py`).
  - 4: 32,018 entries in `script/`; coverage and replacement tested (`tools/text.py test`).
  - 5: marker disc boots, 64 scenes toured, every box measured (`docs/boxes.tsv`), letter spacing patched.
  - 6, mostly done:
    - Every one of the 32,018 entries has English (`tools/batches.py lint` 0, `tools/batches.py check` 0). All batches
      b001-b216 translated/merged; quest text, puzzles, and held menu labels fitted to measured fields; 0 problems in
      `fit.py check`.
    - Textures redrawn and written into the build: `gfx/` for common.ppt's 14 menu headers, hex help pages, telop1
      (5 copies), gv1/gv2 banners and mercenary_bg14; cutin_003/004 kept as illegible handwriting. `tools/ppt.py` encodes;
      `tools/gfx.py` generates; `tools/build.py` writes every copy. Fonts/licences in `docs/fonts.md`.
    - Setup: doctor passes; tests/ run in the check.
    - English ISO `build/tow_rm2_en.iso` builds, `tools/smoke.py` passes, and `tools/debug/jump.py` reaches 64/64
      scenes with English UI (screenshots in `work/qa/jump/`).
    - Reviewer pass started: b001 and b050 approved (no Critical/Important; minor style notes filed in `docs/polish.md`).
    - Polish: hearts (qsummary.064cc), Science Lab consistency, held labels ticked in `docs/polish.md`.
- **Next:**
  1. Finish the reviewer pass over the remaining batches (pairs files: `tools/batches.py pairs bNNN.. --out work/review/...`;
     brief in `.agents/skills/translate-retro-game/assets/reviewer-brief.md`), apply fixes with `batches.py fix`.
  2. Story pass: `tools/batches.py chapters` (extend `docs/synopsis.md` scripts globs so all entries are in chapters; split
     story ev files into chapters of manageable size), `qa_gate.py init/todo/verdict`, fix Critical/Important, re-run.
  3. Remaining polish in `docs/polish.md` (menu wording/credits/QA checks) and movie subtitles for the six voiced movies
     (D6; Whisper transcripts in `work/movie/s*.json`; no `pmf` subtitle/remux tool yet).
  4. Phase 7 one-command check (lint + control codes + `romdiff.py` + gfx check) and phase 9 `tools/release.py`.
- **Open bugs:** crash after a jump to chapter 28, hall to deck; loading race with one monster on entering the forest, on the
  original too (`docs/re/debug.md`).
- **Waiting on the user:** nothing.
- **Noted:** inferred boxes for untoured labels in `fit.py` (`_INFERRED`) should be eyeballed in phase-8 QA; cutin_003/004
  kept Japanese as art; movie subtitles not yet burned in.
