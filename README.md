# Tales of the World: Radiant Mythology 2 — español latinoamericano

Traducción de fans al español latinoamericano de **Tales of the World: Radiant Mythology 2** (PSP, `ULJS00175`, v1.01). Proyecto no afiliado a Bandai Namco.

Rama `es` · [Notas de la versión 1.1.2](docs/es-419/release-notes-v1.1.2.md) · [Versión inglesa 1.1.1](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/tree/main)

La versión [ES 1.1.2](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/releases/tag/v1.1.2-es-419) actualiza 24 textos de diálogos, misiones, menús, el concurso y la guía de combate.

> [!WARNING]
> Haz una copia de seguridad de tus partidas y aplica el parche a la ISO japonesa limpia, incluso si ya usas una versión anterior.

## Descarga el parche 1.1.2

[Español latinoamericano 1.1.2 (ZIP)](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/releases/download/v1.1.2-es-419/TalesOfTheWorldRM2_ES419_v1.1.2.zip) · [Inglés 1.1.1 (ZIP)](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/releases/download/v1.1.1-en/TalesOfTheWorldRM2_EN_v1.1.1.zip)

| Archivo | SHA-256 |
|---|---|
| `TalesOfTheWorldRM2_ES419_v1.1.2.zip` | `6be8d1431a6d7ee5e614df9b2db1f98d56b0c8495472fe5313873f4c34aede82` |
| `TalesOfTheWorldRM2_ES419_v1.1.2.xdelta` | `1776bf058a2fd5fcb8c9e35b044db31c241fcd8bcf6bcab225166830b5798cd2` |

Aplica un solo parche a la ISO japonesa limpia. Si encuentras un error, [envía un informe](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/issues) con una captura, los pasos y la versión del emulador.

## Capturas

| Título | Historia | Misiones |
|:-:|:-:|:-:|
| ![Pantalla de título](docs/es-419/screenshots/01_title.png) | ![Diálogo de historia](docs/es-419/screenshots/02_story.png) | ![Tablero de encargos](docs/es-419/screenshots/05_quests.png) |

| Menú | Tienda | Combate |
|:-:|:-:|:-:|
| ![Menú principal](docs/es-419/screenshots/03_menu.png) | ![Tienda de armas](docs/es-419/screenshots/06_shop.png) | ![Combate](docs/es-419/screenshots/04_battle.png) |

## Parche

Consulta la [guía de instalación](locales/es-419/README.md).

Extrae `TalesOfTheWorldRM2_ES419_v1.1.2.zip`. Contiene el parche xdelta3 y la guía en español. Usa la ISO japonesa limpia, sin parches previos.

```powershell
xdelta3 -d -B 1066598400 -s "Tales of the World Radiant Mythology 2 (JPN).iso" TalesOfTheWorldRM2_ES419_v1.1.2.xdelta tow_rm2_es419.iso
```

ISO japonesa original: 1 066 598 400 bytes, CRC32 `9B3ED950`, SHA-1 `02ca9a344c7e76d080bc110aaad9447248bbf220`.
ISO parcheada de la versión 1.1.2: 1 076 158 464 bytes, CRC32 `F00E3AA4`, SHA-1 `742e3a0458f5fb80dff9d170a90613b58d89e8b4`.

## Qué incluye

- **32 018 textos** (32 011 aprobados, 7 conservados con motivo): historia, skits, misiones, concurso, PNJ, menús, objetos, artes, enemigos, tutoriales y créditos.
- Texturas localizadas y subtítulos en español incrustados en las seis películas con voz.
- Los 165 subtítulos respetan las pausas del diálogo japonés. La versión 1.1.2 conserva la corrección de reproducción en PSP de la versión 1.1.

## Documentación

[Plan](PLAN.es-419.md) · [Estado](docs/es-419/status.json) · [Guía del parche](locales/es-419/README.md) · [Flujo](docs/es-419/flujo.md) · [Estilo](docs/es-419/estilo.md) · [Fase 5](docs/es-419/fase5.md) · [QA fase 6](docs/es-419/fase6.md) · [Verificación fase 7](docs/es-419/fase7.md) · [Decisiones](docs/decisions.md)

## Limitaciones

- Probado solo en PPSSPP headless (no en PSP real ni otro emulador); la fuente de PPSSPP puede variar el espaciado en hardware real.
- El cuelgue raro de carga con `bst020` y el fallo del salto de depuración al capítulo 28 también pertenecen al original/herramienta de depuración.
- El diálogo de guardado de la firmware PSP sigue en inglés; no hubo partida completa ni escucha humana del audio. Detalle en [fase 7](docs/es-419/fase7.md).

## Compilación local

Usa Python 3.12+ y coloca la ISO japonesa limpia en `iso/`. Para preparar un lanzamiento, ejecuta
`python -X utf8 tools/release.py --lang es-419 --version X.Y.Z` con el número de versión correspondiente.
El icono del menú XMB mostrará automáticamente la etiqueta ES y ese número. El parche y el ZIP se guardan en `release/`.

Para probar la etiqueta sin empaquetar el parche, usa `python -X utf8 tools/build.py --lang es-419 --version 1.1.2`.
Si omites `--version` al compilar con `build.py`, se conserva el icono original.
Las herramientas usan la licencia MIT (`LICENSE`).
