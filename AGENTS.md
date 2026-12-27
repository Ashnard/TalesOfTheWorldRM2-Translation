# Tales of the World: Radiant Mythology 2 (PSP) · Español latinoamericano

Start with `PLAN.es-419.md`, `docs/es-419/flujo.md` and `docs/es-419/status.json`. Use `--lang es-419`
for batches, fit, build and release. The commands and decisions below describe
the inherited English baseline. Keep Japanese and English fields intact. English QA results, approvals
and release configuration do not apply to Spanish. Never package the English fallback as Spanish.

Skill: translate-retro-game, project-local; `python tools/skill.py` prints its folder. Read its SKILL.md before ROM,
text or QA work. Run a skill script with `python -X utf8 tools/skill.py <script.py> ...`.

## Commands (run from repo root)
- Check: `python -X utf8 tools/check.py` (original disc rebuilds byte for byte, lint, widths, tests; the pre-commit hook runs this, ~17 s)
- Smoke: `python -X utf8 tools/smoke.py [ISO]` (boots to the first text box, ~7 s)
- Textures: `python -X utf8 tools/ppt.py <archive> <outdir>`
- Warp: `python -X utf8 tools/debug/warp.py room` (~30 s, after each build), then `... warp.py chapter N` (~6 s)
- Movie sound: `python -X utf8 tools/pmf_audio.py <pmf> <at3>`
- Movie speech: `tools/whisper/venv/Scripts/python -X utf8 tools/movie_speech.py <out.json> <wav...>` (offline Whisper)
- Build: `python -X utf8 tools/build.py` (English), `... --marker` (every line shows its id)
- Text: `python -X utf8 tools/text.py test`; widths: `python -X utf8 tools/fit.py check` (`docs/boxes.tsv`)
- Jump: `python -X utf8 tools/debug/jump.py setup --rom ISO`, then `regen`, `go SCENE` or `view "text"` (docs/re/debug.md)
- Batches: `python -X utf8 tools/batches.py split | check bNNN | merge bNNN | fix FILE`
- Release: `python -X utf8 tools/release.py --version X.Y` (patch + verify; phase 9)
- Fresh clone: `git config core.hooksPath tools/hooks`

## Paths
- Original disc: `iso/` (gitignored, SHA-1 in `rom.sha1`). Never write to it. Spike and build output: `work/`, `build/`.
- Emulators and tools: `tools/ppsspp/` (GUI), `tools/ppsspp-headless/` (QA fork), `tools/xdelta3/`, `tools/ffmpeg/`; all
  gitignored, versions in each `SOURCE.txt`. Python packages: pyeboot 0.3.0, numpy, pillow.
- Unpacked disc: `work/disc/`. RE notes index: `docs/re/README.md`. Glossary: `glossary.md`. Plan: `PLAN.md`.

## Rulings
- Edit source files with the file-edit tool, not sed or scripted replaces.
- Decisions and reasons: `docs/decisions.md`. Read before asking the user anything; add new rulings the same session.
- Text is EUC-JP, not Shift-JIS: the skill's Shift-JIS scans (`jpscan.py`, `jp_left.py`) need adapting.
- Ship the re-signed EBOOT, never a decrypted one.
- PPSSPP's font is a stand-in for the PSP's: keep a width margin.

## Status
`docs/status.md`: done, next, open questions. `docs/status.json`: each phase's check and whether it passed.
