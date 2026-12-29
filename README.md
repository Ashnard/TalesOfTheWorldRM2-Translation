# Tales of the World: Radiant Mythology 2 — español latinoamericano

Traducción de fans al español latinoamericano de **Tales of the World: Radiant Mythology 2** (PSP, `ULJS00175`, v1.01). Proyecto no afiliado a Bandai Namco.

Rama `es` · [Notas de la candidata 1.0 RC1](docs/es-419/release-notes-v1.0-rc.1.md) · [Versión inglesa 1.0 RC1](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/tree/main)

> [!WARNING]
> **La RC1 es una versión de prueba. No es la versión final.** Ambas traducciones siguen en pruebas. Haz una copia de seguridad de tus partidas antes de jugar. La etiqueta anterior `v1.0` tampoco indica una versión definitiva.

[Descarga el ZIP de la RC1 en español latinoamericano](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/releases/tag/v1.0-rc.1-es-419). Si encuentras un error, [envía un informe](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/issues) con una captura, los pasos y la versión del emulador.

## Capturas

| Título | Historia | Misiones |
|:-:|:-:|:-:|
| ![Pantalla de título](docs/es-419/screenshots/01_title.png) | ![Diálogo de historia](docs/es-419/screenshots/02_story.png) | ![Tablero de encargos](docs/es-419/screenshots/05_quests.png) |

| Menú | Tienda | Combate |
|:-:|:-:|:-:|
| ![Menú principal](docs/es-419/screenshots/03_menu.png) | ![Tienda de armas](docs/es-419/screenshots/06_shop.png) | ![Combate](docs/es-419/screenshots/04_battle.png) |

## Parche

Consulta la [guía de instalación](locales/es-419/README.md).

Extrae `TalesOfTheWorldRM2_ES419_v1.0-rc.1.zip`. Contiene el parche xdelta3 y la guía en español. Usa la ISO japonesa limpia, sin el parche inglés.

```powershell
xdelta3 -d -B 1066598400 -s "Tales of the World Radiant Mythology 2 (JPN).iso" TalesOfTheWorldRM2_ES419_v1.0-rc.1.xdelta tow_rm2_es419.iso
```

ISO japonesa original: 1 066 598 400 bytes, CRC32 `9B3ED950`, SHA-1 `02ca9a344c7e76d080bc110aaad9447248bbf220`.
ISO parcheada de la RC1 con «Bajas» en el Bestiario: 1 076 158 464 bytes, CRC32 `1E8359EB`, SHA-1 `dd653b8acb0d29277916d7f961b4aea4815b8f3f`.

## Qué incluye

- **32 018 textos** (32 011 aprobados, 7 conservados con motivo): historia, skits, misiones, concurso, PNJ, menús, objetos, artes, enemigos, tutoriales y créditos.
- Texturas localizadas y subtítulos en español incrustados en las seis películas con voz.
- Esta candidata ajusta las comparaciones de equipo y tienda, las categorías de recetas y el espacio para valores en objetos, artes y estado. La fase 6 documenta las pruebas anteriores.

## Documentación

[Plan](PLAN.es-419.md) · [Estado](docs/es-419/status.json) · [Guía del parche](locales/es-419/README.md) · [Flujo](docs/es-419/flujo.md) · [Estilo](docs/es-419/estilo.md) · [Fase 5](docs/es-419/fase5.md) · [QA fase 6](docs/es-419/fase6.md) · [Verificación fase 7](docs/es-419/fase7.md) · [Decisiones](docs/decisions.md)

## Limitaciones

- Probado solo en PPSSPP headless (no en PSP real ni otro emulador); la fuente de PPSSPP puede variar el espaciado en hardware real.
- El cuelgue raro de carga con `bst020` y el fallo del salto de depuración al capítulo 28 también pertenecen al original/herramienta de depuración.
- El diálogo de guardado de la firmware PSP sigue en inglés; no hubo partida completa ni escucha humana del audio. Detalle en [fase 7](docs/es-419/fase7.md).

## Compilación local

Para generar la RC1, usa Python 3.12+, la ISO japonesa limpia en `iso/` y `python -X utf8 tools/release.py --lang es-419 --version 1.0-rc.1`. El parche y el ZIP se guardan en `release/`. Las herramientas usan la licencia MIT (`LICENSE`).
