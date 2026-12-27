# Gotchas for the skill

- emulator-qa.md (PPSSPP): a second run with the same `--out` finds `memstick/PSP/NAND/flash0/font` from the first; sceFont then opens the font another way (handle slot 1) and every glyph not drawn yet fails with 0x80460007 after a savestate load. Use a new `--out` or delete `memstick`.
- platform-psp.md: a game can keep its own table of file positions (here `module/libfile.prx`: { hash, sector, size } for 10,806 files) and ignore the disc's directory. Files that stay within their sectors work without it; the first that moves loads as zeros, silently. Search the disc for a file's sector number before writing the builder, and test with a padded file that has to move.
- pipeline.md (width gate): look for the game's own character width table before measuring boxes; with it the lint is exact. Hooking the draw function on the marker build gives each label's texture width without reading screenshots.
- pipeline.md (width gate): measure the box with full lines *followed by another line*. Here the line break itself takes width, so a line that fits alone made an empty row and hid the first line; the static check passed it.
- pipeline.md (marker build): compare marker screens with the original's for *missing* text, not only for ids: an empty quest list looked like a normal "no requests" answer.
- SKILL.md phase 2: `scene_states.py` has no PSP support; this repo has its own runner, `tools/debug/jump.py regen`.
- emulator-qa.md (viewer): injecting 80 pages at once via `jump.view_dialogue` crashed the debug viewer at 0x08a76938 before its first shot. Use small batches.
