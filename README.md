# Tales of the World: Radiant Mythology 2 — español latinoamericano

Traducción de fans al español latinoamericano de **Tales of the World: Radiant Mythology 2** (PSP, `ULJS00175`, v1.01). Proyecto no afiliado a Bandai Namco.

Rama `es` · [Notas de la versión 1.1.3](docs/es-419/release-notes-v1.1.3.md) · [Versión inglesa 1.1.2](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/tree/main)

**ES 1.1.3** corrige el tiempo de juego en la pantalla de guardado y carga, ajusta el texto de las misiones y mejora los mensajes al recibir objetos. Guarda en otra ranura para ver el tiempo corregido sin sobrescribir tu partida anterior.

> [!WARNING]
> Haz una copia de seguridad de tus partidas y aplica el parche a la ISO japonesa limpia, incluso si ya usas una versión anterior.

## Descarga el parche 1.1.3

Los enlaces se activarán al publicarse cada versión.

[Español latinoamericano 1.1.3 (ZIP)](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/releases/download/v1.1.3-es-419/TalesOfTheWorldRM2_ES419_v1.1.3.zip) · [Inglés 1.1.2 (ZIP)](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/releases/download/v1.1.2-en/TalesOfTheWorldRM2_EN_v1.1.2.zip)

| Archivo | SHA-256 |
|---|---|
| `TalesOfTheWorldRM2_ES419_v1.1.3.zip` | `2d8c550d43b11ade7916ac7bfd5c000015e260302378c30f04bea240bad0e66e` |
| `TalesOfTheWorldRM2_ES419_v1.1.3.xdelta` | `1e9c084ea64fba73b4c9c0e13d64c6a76a2db47b9698b4c31f959e1ebd6fc164` |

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

Extrae `TalesOfTheWorldRM2_ES419_v1.1.3.zip`. Contiene el parche xdelta3 y la guía en español. Usa la ISO japonesa limpia, sin parches previos.

```powershell
xdelta3 -d -B 1066598400 -s "Tales of the World Radiant Mythology 2 (JPN).iso" TalesOfTheWorldRM2_ES419_v1.1.3.xdelta tow_rm2_es419.iso
```

ISO japonesa original: 1 066 598 400 bytes, CRC32 `9B3ED950`, SHA-1 `02ca9a344c7e76d080bc110aaad9447248bbf220`.
ISO parcheada de la versión 1.1.3: 1 076 158 464 bytes, CRC32 `AD880C6F`, SHA-1 `e20e933fcdaf0231f924be72a65ee1cfa2579e25`.

## Qué incluye

- **32 018 textos** (32 011 aprobados, 7 conservados con motivo): historia, skits, misiones, concurso, PNJ, menús, objetos, artes, enemigos, tutoriales y créditos.
- Texturas localizadas y subtítulos en español incrustados en las seis películas con voz.
- Los 165 subtítulos respetan las pausas del diálogo japonés. La versión 1.1.3 conserva la corrección de reproducción en PSP de la versión 1.1.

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

Para probar la etiqueta sin empaquetar el parche, usa `python -X utf8 tools/build.py --lang es-419 --version 1.1.3`.
Si omites `--version` al compilar con `build.py`, se conserva el icono original.
Las herramientas usan la licencia MIT (`LICENSE`).
