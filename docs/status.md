# Status

- **Phase:** 6 (bulk translation). 2026-12-26.
- **Done:**
  - 1: formats, graphics survey, six movies that need subtitles (`docs/re/`).
  - 2: jump tool, 64 scenes, menus, battles and endings, text viewer (`docs/re/debug.md`).
  - 3: whole disc rebuilt byte for byte (`tools/disc.py`).
  - 4: 32,018 entries in `script/`; coverage and replacement tested (`tools/text.py test`).
  - 5: marker disc boots, 64 scenes toured, every box measured (`docs/boxes.tsv`), letter spacing patched.
    2,731 lines are on no toured screen (skits' titles, effects, puzzles, save and network messages): their limit is only
    the Japanese line's own width.
  - 6, started: pilot approved (D11); names, places, enemies and titles in English; glossary, `docs/synopsis.md`,
    `docs/style-reference.md`, `docs/translator-brief.md` written.
- **Next:**
  1. Translate batches b002-b214 (`work/tl/`, made by `tools/batches.py split`; repeats and item sort readings are
     filled in by `merge`) with parallel agents (D12): items and artes
     first, then story, skits, side scenes, quests, menus. Review each, then the story pass.
  2. Setup leftovers from `doctor.py`: a `tests/` run in the check, Build and Release lines in AGENTS.md.
- **Open bugs:** crash after a jump to chapter 28, hall to deck; loading race with one monster on entering the forest, on the
  original too (`docs/re/debug.md`).
- **Waiting on the user:** nothing.
- **Noted:** room names at boot.41e4d0-41e4e8 are on no screen seen yet, so still Japanese; the picture book
  (ev0013) and the ship battle (ev0012) are voiced movies whose subtitles come later (D6).
