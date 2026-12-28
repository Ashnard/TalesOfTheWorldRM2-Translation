# v1.0-beta.1 — Español latinoamericano (beta)

Primera **beta** pública de la traducción al español latinoamericano de **Tales of the World: Radiant Mythology 2** (PSP, `ULJS00175`, v1.01), en la rama `es` de [Ashnard/TalesOfTheWorldRM2-Translation](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation). Es una versión preliminar: puede contener errores de texto o de presentación; los reportes son bienvenidos.

## Descargas

| Archivo | Bytes | SHA-1 | SHA-256 |
|---|---:|---|---|
| `TalesOfTheWorldRM2_ES419_v1.0.zip` (recomendado: parche + guía) | 79 060 491 | `708e884d6f1d9b390cf8b1bd913305a6bde98759` | `a6770a44f7b7e471d1a96f761424530a2e926ee8fae637d9840127d04859f8d5` |
| `TalesOfTheWorldRM2_ES419_v1.0.xdelta` (solo parche) | 79 054 813 | `392c7fdbe29cee0f0ee68f60969f67504833de43` | `e65ae24742df7b3ea0904875db191ae83508ed3f2011e32e7cf6da66b5d0f7a0` |

El ZIP contiene únicamente el parche xdelta3 y la guía en español (`README.md`). **No incluye ninguna ISO.**

## Requisitos y verificación

- ISO japonesa original limpia (`ULJS00175` v1.01): 1 066 598 400 bytes, CRC32 `9B3ED950`, MD5 `d9d7e0b0c0362a365f08e68163265a77`, SHA-1 `02ca9a344c7e76d080bc110aaad9447248bbf220`.
- xdelta3 (probado con 3.1.0) y PPSSPP (probado en headless `qa-4`; no se probó en PSP real).
- Comando de instalación:

```powershell
xdelta3 -d -B 1066598400 -s "Tales of the World Radiant Mythology 2 (JPN).iso" TalesOfTheWorldRM2_ES419_v1.0.xdelta tow_rm2_es419.iso
```

- ISO parcheada esperada: 1 076 160 512 bytes, CRC32 `4061E922`, MD5 `a0e3dcc10fdbff149e003c2f5d59590b`, SHA-1 `1f6fcb68b7b5298f2392bc498220a75ea671b31a`.

## Contenido de la traducción

- **32 018 identificadores de texto** (32 011 aprobados y 7 conservados con motivo): historia, skits, misiones, concurso, PNJ, mapas, menús, objetos, artes, títulos, enemigos, tutoriales, sistema y créditos.
- Texturas localizadas en `locales/es-419/gfx/` y subtítulos en español incrustados en las seis películas con voz.
- Nombres y términos de *Tales* en español latinoamericano neutro; se conservan logotipos, avisos legales y canción de apertura original.

## QA de esta beta

- Controles estáticos limpios (`tools/check.py`, `batches.py check --lang es-419 --complete`, `fit.py check --lang es-419 --complete`).
- 64/64 escenas y 27/27 aperturas de capítulo en la ISO final; 130 hojas de QA visual con veredicto vigente `ok` y 46/46 capítulos del pase de historia `ok`/`fixed`.
- Cobertura real: 1 821/32 018 ID con línea dibujada en pantalla en 67 registros; 31 332 con dispensa documentada en `docs/es-419/text_unshown.tsv` (gira marcadora propia).
- Parche extraído del ZIP aplicado a una copia limpia de la ISO japonesa: reproduce la ISO probada byte a byte; auditoría `patchaudit.py` sin datos originales y EBOOT firmado.

## Limitaciones conocidas

- Solo probado en PPSSPP headless; no en PSP real ni otro emulador. La fuente de PPSSPP puede variar ligeramente el espaciado en hardware real.
- El cuelgue raro de carga con `bst020` y el fallo del salto de depuración al capítulo 28 pertenecen al original o a la herramienta de depuración.
- El diálogo de guardado de la firmware PSP sigue en inglés.
- Sin partida completa de principio a fin ni escucha humana del audio; no se probaron entradas de sinopsis bloqueadas, categorías de equipo vacías en el estado de depuración ni funciones en línea.
- Detalle completo en `docs/es-419/fase6.md` y `docs/es-419/fase7.md` del repositorio (rama `es`).

## Créditos y licencia

Proyecto de fans sin ánimo de lucro, realizado con asistencia de IA y revisión independiente. Herramientas bajo licencia MIT (ver `LICENSE`). El juego y sus textos e imágenes pertenecen a sus respectivos titulares; este proyecto no está afiliado a Bandai Namco. La versión inglesa 1.0 está en la rama `main`.
