# Status

- **Phase:** 6 (bulk translation), 2026-12-26.
- **Done:**
  - 1: formats, graphics survey, six movies that need subtitles (`docs/re/`).
  - 2: jump tool, 64 scenes, menus, battles and endings, text viewer (`docs/re/debug.md`).
  - 3: whole disc rebuilt byte for byte (`tools/disc.py`).
  - 4: 32,018 entries in `script/`; coverage and replacement tested (`tools/text.py test`).
  - 5: marker disc boots, 64 scenes toured, every box measured (`docs/boxes.tsv`), letter spacing patched.
  - 6, mostly done:
    - Every one of the 32,018 entries has English (`batches.py lint` 0, `batches.py check` 0,
      `fit.py check` 0). All batches b001-b216 translated/merged; held labels and puzzle strings fitted to
      measured fields.
    - Textures redrawn and written into the build (`gfx/`): common.ppt 14 menu headers, hex help pages,
      telop1 (5 copies), gv1/gv2 banners, mercenary_bg14; cutin_003/004 kept as illegible handwriting.
      Fonts/licences in `docs/fonts.md`. `tools/ppt.py` encodes; `tools/gfx.py` generates; `build.py` writes
      every copy.
    - Movie subtitles (D6): all six voiced movies translated (`gfx/movie_subs/*.tsv`), burned in and
      timestamp-preservingly remuxed (`tools/pmf_sub.py`, output in `work/movie/out/`, integrated into
      `build.py`). ev3003's baked Japanese title card is replaced with "One month later".
    - Reviewer pass: packs 01-31 complete; fixes applied and checked (`work/review/packNN_fix.tsv`, all
      applied via `batches.py fix`). Packs 05a/05b split from the oversized pack05. b001 and b050 had
      separate approvals. Width-constrained items/skit titles resolved in `work/review/pack_extra_fix.tsv`
      and recorded in `docs/polish.md`.
    - Story pass prepared: `docs/synopsis.md` now defines 46 chapters (story, skits, sidequests, gameshow,
      NPC/map talk, quests, modules; menu/system text covered by the reviewer pass and QA);
      `work/qa/story/manifest.tsv` initialized. Chapters must be regenerated after final review fixes.
    - Polish mostly ticked in `docs/polish.md`; fixed B001/B050 minors, hearts, Science Lab, terminology.
  - Setup: doctor tests `doctor.py` passes; tests/ run in `tools/check.py`.
  - English ISO builds (with textures and subtitle movies), smoke passes, jump reaches 64/64 scenes.
  - `tools/jp_left.py` (EUC-JP scan), `tools/textcover.py`, `tools/release.py` (config for this repo),
    `docs/jp_kept.txt` prepared.
- **Next:**
  1. Review packs 27-31 (batches b182-b216) with the same reviewer dispatch; apply fixes.
  2. Regenerate story chapters (`batches.py chapters`, `qa_gate.py init work/qa/story/manifest.tsv ...`)
     and run the story reviewers over all chapters (`qa_gate.py check work/qa/story/manifest.tsv
     work/qa/story/verdicts`), fixing issues and re-reviewing changed chapters.
  3. Rebuild `build/tow_rm2_en.iso` with all fixes/subtitles; verify all subtitles/title card and run
     `tools/check.py`.
  4. Finish remaining polish items (QA screen checks, credits note), Phase 7 checks (including EUC-JP
     jp_left/textcover setup), Phase 8 emulator QA tour/verdicts/text cover, then Phase 9 release tooling.
  5. Stop for the user's D7 release approval before publishing.
- **Open bugs:** crash after a jump to chapter 28, hall to deck; loading race with one monster on entering the
  forest, on the original too (`docs/re/debug.md`).
- **Waiting on the user:** nothing.
- **Noted:** inferred boxes for untoured labels in `fit.py` (`_INFERRED`) should be eyeballed in QA;
  cutin_003/004 kept as art; subtitles require rebuilding the six movie PMFs (cached in `work/movie/out/`).
