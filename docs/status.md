# Historical English build report

The [Spanish 1.1.2 release](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/releases/tag/v1.1.2-es-419) is available on GitHub. [Download the ZIP](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/releases/download/v1.1.2-es-419/TalesOfTheWorldRM2_ES419_v1.1.2.zip) or [check the file hashes](es-419/release-notes-v1.1.2.md#verificación).
ZIP SHA-256 `6be8d1431a6d7ee5e614df9b2db1f98d56b0c8495472fe5313873f4c34aede82`

- **Phase:** 9 passed locally on 2026-12-27. The checksums below identify that earlier internal build only.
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
  - 7: check, story and polish passed. The viewer displayed all 220 labels relying on peer widths.
  - 8: English ISO SHA-1 `fa4032ebee6154f20a1fca90f50c7ed418fc5846` passed smoke, Japanese scan,
    64/64 scenes and 92/92 visual sheets (15 identical carries). Retested the dungeon menu with Triangle.
    Marker logs identified 689 strings, with 31,329 waived. See `docs/bugs.md` for scope.
  - 9: All 27 chapter starts passed. The release pipeline rebuilt the tested ISO, reapplied the patch
    to a clean copy and passed the patch audit (74.9 MiB of new data under the configured 128 MiB limit).
    Extracted the ZIP and independently verified the README command, hashes and byte-for-byte result.
    - `release/TalesOfTheWorldRM2_EN_v1.0.zip` SHA-256 `f96b742bf5506942476a70951b84939db2762ab67850999004705ee69a0228c6`
    - `release/TalesOfTheWorldRM2_EN_v1.0.xdelta` SHA-256 `19ea6c03207fc121cdbd31edc4c9e8a7f4b2ffc4f88634dd854e84888875a4b3`
- **Publication:** The internal archive stayed local. The final packages were subsequently approved and published.
- **Open bugs:** crash after a jump to chapter 28, hall to deck; loading race with one monster on entering the
  forest, on the original too (`docs/re/debug.md`).
- **Waiting on the user:** nothing.
- **Noted:** inferred boxes for untoured labels in `fit.py` (`_INFERRED`) should be eyeballed in QA;
  cutin_003/004 kept as art; subtitles require rebuilding the six movie PMFs (cached in `work/movie/out/`).
