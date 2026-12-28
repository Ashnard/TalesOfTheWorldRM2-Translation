# Tales of the World: Radiant Mythology 2 — español latinoamericano

Traducción de fans al español latinoamericano de **Tales of the World: Radiant Mythology 2** (PSP, `ULJS00175`, v1.01). Proyecto no afiliado a Bandai Namco.

Repositorio: [Ashnard/TalesOfTheWorldRM2-Translation](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation) · Rama `es` (español) · La versión inglesa 1.0 está en [`main`](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/tree/main) · Descargas en [Releases](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/releases).

**Estado:** parche local v1.0 construido y verificado; **no publicado** (requiere autorización expresa aparte). ISO de referencia: `build/tow_rm2_es419.iso` · SHA-1 `1f6fcb68b7b5298f2392bc498220a75ea671b31a`.

## Capturas

| Título | Historia | Misiones |
|:-:|:-:|:-:|
| ![Pantalla de título](docs/es-419/screenshots/01_title.png) | ![Diálogo de historia](docs/es-419/screenshots/02_story.png) | ![Tablero de encargos](docs/es-419/screenshots/05_quests.png) |

| Menú | Tienda | Combate |
|:-:|:-:|:-:|
| ![Menú principal](docs/es-419/screenshots/03_menu.png) | ![Tienda de armas](docs/es-419/screenshots/06_shop.png) | ![Combate](docs/es-419/screenshots/04_battle.png) |

## Parche

La guía para jugadores está en [locales/es-419/README.md](locales/es-419/README.md). El paquete local es
`release/TalesOfTheWorldRM2_ES419_v1.0.zip` (solo parche xdelta3 + guía en español; no incluye ninguna ISO).

```powershell
xdelta3 -d -B 1066598400 -s "Tales of the World Radiant Mythology 2 (JPN).iso" TalesOfTheWorldRM2_ES419_v1.0.xdelta tow_rm2_es419.iso
```

ISO japonesa original: 1 066 598 400 bytes, CRC32 `9B3ED950`, SHA-1 `02ca9a344c7e76d080bc110aaad9447248bbf220`.
ISO parcheada: 1 076 160 512 bytes, CRC32 `4061E922`, SHA-1 `1f6fcb68b7b5298f2392bc498220a75ea671b31a`. Se verificó que el parche extraído del ZIP aplicado a una copia limpia reproduce la ISO probada byte a byte.

## Qué incluye

- **32 018 textos** (32 011 aprobados, 7 conservados con motivo): historia, skits, misiones, concurso, PNJ, menús, objetos, artes, enemigos, tutoriales y créditos.
- Texturas localizadas y subtítulos en español incrustados en las seis películas con voz.
- QA propio: 64 escenas, 27 aperturas de capítulo, 130 hojas visuales, 46 capítulos de historia, inventario ampliado, prueba sonora, sinopsis, guardado y controles estáticos limpios.

## Documentación

[Plan](PLAN.es-419.md) · [Estado](docs/es-419/status.json) · [Guía del parche](locales/es-419/README.md) · [Flujo](docs/es-419/flujo.md) · [Estilo](docs/es-419/estilo.md) · [Fase 5](docs/es-419/fase5.md) · [QA fase 6](docs/es-419/fase6.md) · [Verificación fase 7](docs/es-419/fase7.md) · [Decisiones](docs/decisions.md)

## Limitaciones

- Probado solo en PPSSPP headless (no en PSP real ni otro emulador); la fuente de PPSSPP puede variar el espaciado en hardware real.
- El cuelgue raro de carga con `bst020` y el fallo del salto de depuración al capítulo 28 también pertenecen al original/herramienta de depuración.
- El diálogo de guardado de la firmware PSP sigue en inglés; no hubo partida completa ni escucha humana del audio. Detalle en [fase 7](docs/es-419/fase7.md).

## Compilación local

Requisitos: Python 3.12+, ISO japonesa limpia en `iso/` y `python -X utf8 tools/release.py --lang es-419 --version 1.0` (genera el parche y el ZIP en `release/`, ignorado por git). Herramientas bajo licencia MIT (`LICENSE`).
