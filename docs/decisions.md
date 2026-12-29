# Decisions

## Español latinoamericano

El usuario aprobó el piloto de 120 entradas del commit `1cbcb44` y autorizó iniciar
la fase 4 con agentes en paralelo. Mantener el tono y los términos del piloto para
dar continuidad a la traducción. La publicación requiere autorización aparte.

## Fase 6 (QA en emulador)

- Los nombres de objeto/receta que se muestran en las listas de dos columnas de
  la bolsa se limitan a ≤194 unidades (el límite real del widget es ~196; el
  valor 230 de fichas/tiendas no aplica ahí). Se corrigieron 64 nombres y sus
  duplicados de lectura/receta.
- El lector de sinopsis del juego inserta un hueco tras el carácter 25 de cada
  línea de `recap`: el render envuelve los recaps a ≤25 caracteres y se
  mantiene el límite de 128 líneas (se condensaron 5 recaps largos).
- Los prompts de botón de 128×24 usan textos que caben en su posición fija
  (`OK`, `Página`, `Salir`); los de 256×24 usan `Atrás`; las etiquetas de una
  línea se ajustaron al ancho real medido en captura (p. ej. `Puntos grado`,
  `Info objetivo`, `Reglas`, `Marcas`, `Ley`, `Máx`).
- El prefijo de efecto de objeto de 14 bytes usa `Grupo entero: ` (14 bytes con
  espacio final); cualquier prefijo de esa familia no puede superar 14 bytes.
- Los falsos positivos de QA se documentan en `docs/es-419/fase6.md`
  (fragmento de fondo `.mester` en `class_change`, `章` D16, diálogo de
  firmware en guardado, `???` de dificultad, cadenas originales).

## Publicación de la versión final 1.0

El usuario autorizó la publicación de las versiones finales en [español](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/releases/tag/v1.0-es-419)
e [inglés](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/releases/tag/v1.0-en). El paquete vigente se documenta en las [notas de la versión 1.0](es-419/release-notes-v1.0.md).

## Historial de la candidata 1.0 RC1

Ambos idiomas usaron `1.0-rc.1` primero en pruebas privadas y después como
versiones preliminares públicas. Se conservan las [notas de la candidata](es-419/release-notes-v1.0-rc.1.md).

## Fase 7 (parche local anterior)

- El paquete interno `TalesOfTheWorldRM2_ES419_v1.0.zip` (parche xdelta3 y
  guía en español) se mantuvo en local durante esa fase.
- La compilación de referencia es `build/tow_rm2_es419.iso`, SHA-1
  `1f6fcb68b7b5298f2392bc498220a75ea671b31a`; el parche se audita con
  `patchaudit.py`, se reaplica a una copia limpia de la ISO japonesa y se
  compara byte a byte con la compilación probada.
- El pase de historia (`work/qa/es-419/story/`, 46 capítulos) y la cobertura
  de texto (`work/qa/es-419/cover/` de la gira marcadora española,
  `docs/es-419/text_unshown.tsv`) son propios de es-419; no se reutilizan
  aprobaciones ni exenciones inglesas.

## English baseline

The user's rulings, newest last. If a later decision replaces one, mark the old one "replaced by D<n>".
D1-D8 were the plan's proposed defaults; the user approved the plan ("Go ahead") without changing any. They were invited
to change them before the pilot, so confirm there.

| # | Date | Question | Decision and reason |
|---|---|---|---|
| D1 | 2026-12-26 | Honorifics, name order | Dropped, tone carried by wording; Western order |
| D2 | 2026-12-26 | Name source | Official English Tales names and artes; Hepburn only when none exists |
| D3 | 2026-12-26 | Credits | Staff names in English letters |
| D4 | 2026-12-26 | Abbreviations | Avoid; widen boxes or add pages first |
| D5 | 2026-12-26 | Text in images | Redraw all except logos and copyright lines |
| D6 | 2026-12-26 | Movies | English subtitles wherever there is speech |
| D7 | 2026-12-26 | Approvals | User approves the pilot and the release; the rest runs through its checks |
| D8 | 2026-12-26 | Existing figordo4 patch (tagged MTL) | Translate fresh; do not copy its text |
| D9 | 2026-12-26 | Commit identity | GitHub account Ashnard with its no-reply address, set for this repo only |
| D10 | 2026-12-26 | Opening song (`title.pmf`) | No subtitles; leave the movie as it is. The six movies with speech still follow D6 |
| D11 | 2026-12-26 | Pilot | Approved ("Approve the pilot"): style, voices and name spellings as in `docs/pilot/`; bulk translation may start |
| D12 | 2026-12-26 | Bulk translation | Parallel translator agents ("Use parallel agents"); the main session checks, reviews and merges |
| D13 | 2026-12-26 | ev0907.008 | Keep “GODDAMN!” as the user approved during the dialogue review. |
| D14 | 2026-12-26 | Scrolling text width | English in `recap`, `guide_body` and `qsummary` wraps to the widths the game actually shows (300/335/330 units) via `EN_LIMIT` in `tools/fit.py`; `docs/boxes.tsv` keeps the measured Japanese box limits |
| D15 | 2026-12-26 | Class list name field | Keep "Swordsman" everywhere; widen the class-change name column from 60 to 80 px in `tools/build.py` (`0x18E2FC`) instead of shortening the word |
| D16 | 2026-12-26 | Debug chapter menu `章` | Leave the developers' chapter-select `章` suffixes as original Japanese: a non-retail debug-room screen, waived in visual QA like `full/chapter_1`/`full/chapter_30` |
| D17 | 2026-12-26 | Shop category bar | Show the category name alone (`%s`) instead of "Category:"/"Type:" because the R-button badge covers its tail; the category icon and shop list give the context |
| D18 | 2026-12-27 | Recap buffer / trailing newline | Every recap body ends with the original trailing `\n`: the game's line wrapper only stops at the NUL after a newline; without it the wrapper runs into the next entry and overflows its 128-line buffer, crashing the synopsis screen. Keep recap entries <=128 lines (`docs/boxes.tsv` recap = 128), so `recap.ep38.1` is condensed to 127 lines |
