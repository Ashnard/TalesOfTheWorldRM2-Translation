# Status

- **Phase:** 6 (pilot batch, for the user's approval). 2026-12-26.
- **Done:**
  - 1: formats, graphics survey, six movies that need subtitles (`docs/re/`).
  - 2: jump tool, 64 scenes, menus, battles and endings, text viewer (`docs/re/debug.md`).
  - 3: whole disc rebuilt byte for byte (`tools/disc.py`).
  - 4: 32,018 entries in `script/`; coverage and replacement tested (`tools/text.py test`).
  - 5: marker disc boots, 64 scenes toured, every box measured (`docs/boxes.tsv`), letter spacing patched.
    2,731 lines are on no toured screen (skits' titles, effects, puzzles, save and network messages): their limit is only
    the Japanese line's own width.
- **Next:**
  1. After approval: docs/style-reference.md and translator brief from the pilot, name/item/skill tables, then the
     story in batches (`tools/batches.py`).
  2. Setup leftovers from `doctor.py`: a `tests/` run in the check, Build and Release lines in AGENTS.md.
- **Open bugs:** crash after a jump to chapter 28, hall to deck; loading race with one monster on entering the forest, on the
  original too (`docs/re/debug.md`).
- **Waiting on the user:** approval of the pilot (`docs/pilot/`: prologue, 195 lines and labels) and its name
  spellings (Panille, Ruca, Illia, Caius, Rubia, Amer Cave). No bulk translation before that.
- **Noted:** room names at boot.41e4d0-41e4e8 are on no screen seen yet, so still Japanese; the picture book
  (ev0013) and the ship battle (ev0012) are voiced movies whose subtitles come later (D6).
