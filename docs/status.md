# Status

- **Phase:** 5 (marker build, box measurements). 2026-12-26.
- **Done:**
  - 1: formats, graphics survey, six movies that need subtitles (`docs/re/`).
  - 2: jump tool, 56 scenes, menus, battles and endings, text viewer (`docs/re/debug.md`).
  - 3: whole disc rebuilt byte for byte (`tools/disc.py`).
  - 4: 32,018 entries in `script/`; coverage and replacement tested (`tools/text.py test`).
- **Next:**
  1. `tools/build.py`, marker build, `docs/boxes.tsv`.
  2. Glossary, batch tool, pilot for the user's approval. No bulk translation before that.
  3. Setup leftovers from `doctor.py`: a `tests/` run in the check, Build and Release lines in AGENTS.md.
- **Open bugs:** crashes after chapter jumps, chapter 28 hall to deck and chapter 9 world map to forest; may be the
  tool's doing (`docs/re/debug.md`).
- **Waiting on the user:** nothing.
