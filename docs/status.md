# Status

- **Phase:** 2 (debug tool), chapter jump works. 2026-12-26. Phase 1 is done except for speech in the movies.
- **Done:** repo and tools set up; original boots headless and takes input; all archive and script formats solved with a
  byte-exact check; EBOOT decrypt, edit, re-sign and boot proven; English draws proportionally without a font patch;
  images with Japanese listed; script commands, quest and dungeon text references mapped; jump to all 27 chapters in
  the developers' menu from a cold boot (`docs/re/debug.md`).
- **Next:**
  1. Phase 2: scene, battle, menu and ending jumps; string viewer; `tools/debug/scenes.tsv`.
  2. Phase 3: ISO-level identity test.
  3. Setup leftovers from `doctor.py`: a `tests/` run in the check, Build and Release lines in AGENTS.md.
- **Open bugs:** crash going back to the deck in chapter 28 after a jump; may be the tool's doing (`docs/re/debug.md`).
- **Waiting on the user:** how to check the 13 movies (14 minutes) for speech.
