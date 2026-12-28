# Fase 7 · Parche local y autorización

## Estado

Fase completada **en local**. El parche y el ZIP están en `release/` (ignorado
por git) y **no se han publicado, subido ni distribuido**. La publicación
requiere autorización expresa y separada del usuario.

- Paquete: `release/TalesOfTheWorldRM2_ES419_v1.0.zip`
- Parche: `release/TalesOfTheWorldRM2_ES419_v1.0.xdelta`
- Guía incluida en el ZIP: `README.md` (generada desde
  `locales/es-419/README.md` con los valores de versión y hashes ya
  sustituidos; solo contiene el parche y la guía en español).

## Cambios de preparación (fase 7)

- `tools/release.py --lang es-419` ya existía en el repositorio con la
  configuración española; se comprobó y usó tal cual:
  - `GAME=TalesOfTheWorldRM2_ES419`, `BUILT=build/tow_rm2_es419.iso`,
    guía `locales/es-419/README.md`;
  - `build.py --lang es-419`, `smoke.py`, `jp_left.py` con
    `docs/es-419/jp_kept.txt`, `textcover.py` con
    `work/qa/es-419/cover` y `docs/es-419/text_unshown.tsv`,
    `fit.py check --lang es-419 --complete` y los pasos de QA visual e
    historia.
- `tools/jp_left.py`: `--known` ahora filtra realmente los identificadores
  declarados (antes los leía pero no los aplicaba). Quedan declarados los 4
  rótulos `mapShip_f3.001–004` de la sala de depuración (D16).
- Documentos nuevos en español: `README.md` de la raíz,
  `locales/es-419/README.md` (guía del ZIP), `docs/es-419/polish.md`,
  `docs/es-419/bugs.md`, `docs/es-419/jp_kept.txt` y
  `docs/es-419/text_unshown.tsv`.
- Capturas de página propias en `docs/es-419/screenshots/` (4 PNG:
  `01_title.png`, `02_story.png`, `03_menu.png`, `04_battle.png`),
  capturadas de la ISO española y registradas en el commit `bc1e575`.
- Pase de historia en español: `batches.py chapters --lang es-419` generó 46
  capítulos; se revisaron con subagentes independientes y se corrigieron los
  defectos encontrados antes de liberar:
  - `recap.ep59.1`: acentos y `¿` corrompidos a `?` en el recap condensado;
  - `ev0302_1.001`: sujeto invertido («Debí haber venido con ellos» →
    «Debieron haber venido con nosotros»);
  - tratamiento de Harold como mujer (`la doctora Harold`) en
    `mapShip_f0.025`, `npc_mapShip_f0.026`, `npc_mapShip_f0.059` y las líneas
    de `sq000_05`; «la capitana» para Chat en `mapShip_g6.056` y su copia NPC;
  - nombre de objeto `Spectacles`/`lupa` → `Lentes` en los resúmenes de
    misión (`qsummary`, 10 entradas) y en `mapShip_g1.002`/copia NPC;
  - nombres de objeto con `?` literal: `Polainas de samurái`,
    `Escudo de oración`, `Máscara de rogativa` (`boot.3f6bec`, `boot.3f706c`,
    `boot.3f7434`, `boot.3f7444`).
  Tras corregirlos se regeneraron los capítulos, se re-revisaron los 10
  capítulos afectados y `qa_gate.py check` dio 46/46 hojas `ok`/`fixed`, 0
  pendientes y 0 obsoletas.
- Cobertura `textcover`: se construyó una gira marcadora española propia
  (`build.py --lang es-419 --marker` → `build/marker_es419.iso`, SHA-1
  `22e6aac26e56b6f2e2c2d61c273a50316c1f263b`, 64/64 escenas), se guardaron
  64 registros en `work/qa/es-419/cover/` y se generó
  `docs/es-419/text_unshown.tsv` con 31 332 dispensas explicadas por tipo
  (historia, sistema/menú, módulos); `textcover.py` da 32 018 cadenas
  cubiertas (686 mostradas por la gira marcadora + 31 332 con dispensa).
  Es una medida distinta de la cobertura real por líneas dibujadas de
  `docs/es-419/coverage.json` (1 821/32 018); ambas quedan documentadas.

## Cadena de publicación ejecutada

Comando:

```powershell
python -X utf8 tools/release.py --lang es-419 --version 1.0
```

Todos los pasos de la cadena pasaron:

- `build`: `build/tow_rm2_es419.iso`, 32 011 cadenas en 1 639 archivos,
  1 076 160 512 bytes, SHA-1 `1f6fcb68b7b5298f2392bc498220a75ea671b31a`.
- `tests`: `tools/check.py` sin problemas (identidad del disco original
  reconstruida byte a byte incluida).
- `smoke`: exit 0, `final yes`, llega a la primera caja de texto.
- `jp_left`: 0 cadenas japonesas restantes con `docs/es-419/jp_kept.txt`.
- `qa_gate`: 130 hojas visuales y 46 capítulos de historia, 0 sin veredicto,
  0 no-ok, 0 obsoletas; `.build` ligado a la ISO final.
- `page_shots`: 4 capturas españolas en `docs/es-419/screenshots/` en HEAD.
- `textcover`: 32 018 cadenas cubiertas, 0 sin cubrir.
- `boxes`: `fit.py check --lang es-419 --complete` sin problemas.
- `polish`/`bugs`: `docs/es-419/polish.md` y `docs/es-419/bugs.md` con todas
  las casillas marcadas.
- `readme`: `README.md` y `locales/es-419/README.md` sin marcadores de
  plantilla pendientes.
- `patch`, `re-apply`, `audit` y ZIP: ver abajo.

## Hashes y auditoría

### Imágenes

| Imagen | Bytes | CRC32 | MD5 | SHA-1 |
|---|---:|---|---|---|
| ISO japonesa original (`ULJS00175` v1.01) | 1 066 598 400 | `9B3ED950` | `d9d7e0b0c0362a365f08e68163265a77` | `02ca9a344c7e76d080bc110aaad9447248bbf220` |
| ISO española final probada | 1 076 160 512 | `4061E922` | `a0e3dcc10fdbff149e003c2f5d59590b` | `1f6fcb68b7b5298f2392bc498220a75ea671b31a` |

### Parche y paquete

| Artefacto | Bytes | SHA-1 |
|---|---:|---|
| `TalesOfTheWorldRM2_ES419_v1.0.xdelta` | 79 054 813 | `392c7fdbe29cee0f0ee68f60969f67504833de43` |
| `README.md` dentro del ZIP | 5 414 | `b22ad51fe35d80f3aa525fcf316f5dbc86322582` |
| `TalesOfTheWorldRM2_ES419_v1.0.zip` | 79 060 491 | `708e884d6f1d9b390cf8b1bd913305a6bde98759` |

El ZIP contiene exactamente dos miembros:
`TalesOfTheWorldRM2_ES419_v1.0.xdelta` y `README.md` (guía en español, sin
marcadores `{VERSION}`/`{BASE}`/`{PATCHED}` sin sustituir). No contiene ISO,
parches de la versión inglesa ni archivos de trabajo.

### Auditoría del parche (`patchaudit.py`)

- `TalesOfTheWorldRM2_ES419_v1.0.xdelta` transporta 74,9 MB
  (78 557 139 bytes) de contenido propio; el archivo de parche mide 75,4 MB.
- Contenido propio listado por la auditoría: las seis películas con
  subtítulos incrustados (`ev3003`, `ev3002`, `ev0013`, `ev0012`, `ev0709`,
  `ev2811`), `EBOOT.BIN` (6,7 MB) y `puzzle/hex_help.arc` (0,1 MB).
- Resultado: `ok: no original data found in the patch`; no hay datos
  originales transportados ni un EBOOT PSP sin firmar/plano.
- El parche se generó con xdelta3 3.1.0 (`-A=` sin cabecera con rutas
  locales, `-B`/`-W`/`-I` y índice `-C 16,8,4,128,16,64,128`), y se reaplicó
  con `xdelta3 -d` sobre una copia limpia de la ISO japonesa.

### Auditoría del EBOOT firmado

- `EBOOT.BIN` original: 6 595 456 bytes, SHA-1
  `1b3c09dd01b4411db9c1f13f9ae96a2037ba0223`, cabecera `7e505350` (`~PSP`),
  no es un ELF plano; descifra correctamente con pyeboot.
- `EBOOT.BIN` de la ISO española: 7 053 440 bytes, SHA-1
  `c91d6900bfeddd33dcd7faf1d69a0ef838c55513`, cabecera `7e505350`
  (`~PSP`), **no es un ELF plano**; descifra correctamente con pyeboot a un
  ELF de 7 053 096 bytes (SHA-1
  `dc7af956df35e70f188fc24703012344aad3d017`). Se despachó firmado desde
  `build.py` (`Resigning EBOOT file with tag D91605F0`) y es el que entra en
  la ISO y en el parche.
- `BOOT.BIN` (copia plana que la PSP no ejecuta) permanece como en el
  original.

### Prueba del paquete extraído

Se extrajo el ZIP a un directorio temporal, se copió la ISO japonesa limpia a
otro archivo, se aplicó el `.xdelta` extraído con `xdelta3 -d` y el resultado
se comparó byte a byte con `build/tow_rm2_es419.iso`:

- salida de `xdelta3`: exit 0;
- `filecmp.cmp(..., shallow=False)`: **idéntico byte por byte**;
- tamaño/CRC32/MD5/SHA-1 de la salida: 1 076 160 512 /
  `4061E922` / `a0e3dcc10fdbff149e003c2f5d59590b` /
  `1f6fcb68b7b5298f2392bc498220a75ea671b31a`, iguales a la compilación
  probada;
- la guía extraída no contenía marcadores pendientes y mostraba la versión
  1.0 y los hashes finales.

## Limitaciones registradas

Se mantienen las limitaciones de la fase 6 (detalle en `docs/es-419/fase6.md`):
pruebas solo en PPSSPP headless y no en PSP real ni otro emulador; la fuente de
PPSSPP sustituye a la del sistema PSP; diálogo de guardado de firmware en
inglés; sin escucha humana del audio; sin partida completa de principio a fin;
sin probar entradas de sinopsis bloqueadas, categorías de equipo vacías en el
estado de depuración ni funciones en línea; el paquete es local y no se ha
publicado.

## Autorización

El paquete se conserva en `release/` (ignorado por git) a la espera de
**autorización expresa de publicación**. No se ejecutó ninguna subida,
release ni publicación.

## Repositorio y releases preparadas

- Repositorio destino: `Ashnard/TalesOfTheWorldRM2-Translation` (público,
  rama por defecto `main`); **aún no existe remoto configurado ni se subió
  nada**.
- Ramas del mismo repositorio: `main` = versión inglesa 1.0; `es` = versión
  española (beta).
- Releases preparadas localmente:
  - `v1.0` sobre `main`: `TalesOfTheWorldRM2_EN_v1.0.zip` (79 058 789 bytes,
    SHA-1 `9d69085820d0cf2a29a092657c8790f507cf1b41`, SHA-256
    `a992cea5d7e33f40fe94159a21098c009937efd87a09d460c024147368843140`)
    y `TalesOfTheWorldRM2_EN_v1.0.xdelta` (79 053 429 bytes, SHA-1
    `de6868af158ca7731d6b2a2ac8fb70e7517ac958`). Notas:
    `docs/releases/v1.0.md` en `main`.
  - `v1.0-beta.1` sobre `es`: `TalesOfTheWorldRM2_ES419_v1.0.zip`
    (79 060 491 bytes, SHA-1 `708e884d6f1d9b390cf8b1bd913305a6bde98759`,
    SHA-256 `a6770a44f7b7e471d1a96f761424530a2e926ee8fae637d9840127d04859f8d5`)
    y `TalesOfTheWorldRM2_ES419_v1.0.xdelta` (79 054 813 bytes, SHA-1
    `392c7fdbe29cee0f0ee68f60969f67504833de43`). Notas:
    `docs/es-419/release-notes-v1.0-beta.1.md`.
- Ambos juegos de assets están copiados en `release/` (local, ignorado) para
  subirlos cuando se autorice la publicación; la release inglesa `v1.0` es
  estable y la española `v1.0-beta.1` debe marcarse como pre-release.
