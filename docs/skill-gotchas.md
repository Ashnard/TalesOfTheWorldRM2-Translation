# Gotchas for the skill

- emulator-qa.md (PPSSPP): a second run with the same `--out` finds `memstick/PSP/NAND/flash0/font` from the first; sceFont then opens the font another way (handle slot 1) and every glyph not drawn yet fails with 0x80460007 after a savestate load. Use a new `--out` or delete `memstick`.
- SKILL.md phase 2: `scene_states.py` has no PSP support; this repo has its own runner, `tools/debug/jump.py regen`.
