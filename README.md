# Tales of the World: Radiant Mythology 2 — español latinoamericano

Traducción de fans al español latinoamericano de **Tales of the World: Radiant Mythology 2** (PSP, `ULJS00175`, versión 1.01). Es un proyecto de fans; no está afiliado a Bandai Namco.

**Estado:** parche local v1.0 construido y verificado. **No publicado** (requiere autorización expresa aparte).
**Compilación de referencia:** `build/tow_rm2_es419.iso` — SHA-1 `1f6fcb68b7b5298f2392bc498220a75ea671b31a`.

## Capturas

| Título | Historia |
|:-:|:-:|
| ![Pantalla de título](docs/es-419/screenshots/01_title.png) | ![Diálogo de historia](docs/es-419/screenshots/02_story.png) |

| Menú | Combate |
|:-:|:-:|
| ![Menú principal](docs/es-419/screenshots/03_menu.png) | ![Combate](docs/es-419/screenshots/04_battle.png) |

## Cómo parchear

La guía para jugadores que va dentro del ZIP está en `locales/es-419/README.md`. El paquete local es
`release/TalesOfTheWorldRM2_ES419_v1.0.zip` e incluye solo el parche xdelta3 y esa guía en español.

- ISO japonesa original (ULJS00175 v1.01): 1 066 598 400 bytes, CRC32 `9B3ED950`, MD5
  `d9d7e0b0c0362a365f08e68163265a77`, SHA-1 `02ca9a344c7e76d080bc110aaad9447248bbf220`.
- ISO parcheada: 1 076 160 512 bytes, CRC32 `4061E922`, MD5 `a0e3dcc10fdbff149e003c2f5d59590b`,
  SHA-1 `1f6fcb68b7b5298f2392bc498220a75ea671b31a`.
- Comando: `xdelta3 -d -B 1066598400 -s "Tales of the World Radiant Mythology 2 (JPN).iso" TalesOfTheWorldRM2_ES419_v1.0.xdelta tow_rm2_es419.iso`.

No se incluye ninguna ISO en el repositorio ni en el paquete.

## Qué incluye

- 32 018 identificadores de texto: historia, skits, misiones, concurso, PNJ, mapas, menús, objetos, artes,
  títulos, enemigos, tutoriales, sistema y créditos (32 011 aprobados y 7 conservados con motivo).
- Texturas localizadas en `locales/es-419/gfx/` y subtítulos en español incrustados en las seis películas con voz.
- Controles estáticos limpios (`tools/check.py`, `batches.py check --lang es-419 --complete`,
  `fit.py check --lang es-419 --complete`), gira de 64 escenas, 27 aperturas de capítulo, QA visual de 130
  hojas, inventario ampliado, prueba sonora, sinopsis, guardado y revisión de textos.

## Documentación

- [Plan y criterios de aceptación](PLAN.es-419.md)
- [Estado de las fases](docs/es-419/status.json)
- [Piloto de revisión](docs/es-419/piloto/revision.html)
- [Flujo de traducción](docs/es-419/flujo.md)
- [Fuente y pruebas](docs/es-419/fuente.md)
- [Estilo y términos](docs/es-419/estilo.md)
- [Fase 4 · traducción y revisión](docs/es-419/fase4.md)
- [Fase 5 · gráficos y subtítulos](docs/es-419/fase5.md)
- [Fase 6 · QA en emulador](docs/es-419/fase6.md)
- [Fase 7 · parche local y verificación](docs/es-419/fase7.md)
- [Cobertura medida](docs/es-419/coverage.json)
- [Decisiones](docs/decisions.md)

## Limitaciones conocidas

- Solo se probó en PPSSPP headless; no en PSP real ni en otro emulador. La fuente de PPSSPP sustituye a la del
  sistema PSP y el espaciado puede variar ligeramente en hardware real.
- El cuelgue raro de carga del monstruo `bst020` también ocurre con el disco original bajo emulación.
- El fallo al saltar al capítulo 28 pertenece a la herramienta de depuración, no a la partida normal.
- El diálogo de guardado del sistema PSP permanece en inglés (firmware).
- No se realizó una partida completa, no hubo escucha humana del audio y no se probaron funciones en línea.
- Detalle completo de pantallas no probadas en `docs/es-419/fase6.md` y `docs/es-419/fase7.md`.

## Compilación y verificación local

Desde la raíz del repositorio, con Python 3.12 o superior y la ISO japonesa limpia en
`iso/Tales of the World Radiant Mythology 2 (JPN).iso`:

```powershell
python -X utf8 tools/build.py --lang es-419
python -X utf8 tools/check.py
python -X utf8 tools/release.py --lang es-419 --version 1.0
```

El parche y el ZIP se generan en `release/` (ignorado por git). Las herramientas son MIT (ver `LICENSE`).
