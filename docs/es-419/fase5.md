# Gráficos y subtítulos de es-419

Fase completada y verificada sobre la ISO de vista previa con los 32 011 textos
en español y los 7 conservados. Los recursos de `locales/es-419/gfx/` se cuentan
aparte de los 32 018 identificadores.

## Gráficos

Se regeneraron siete PNG a partir del disco japonés (`locales/es-419/gfx/`):
`common.png`, `hex_help_0.png`, `hex_help_1.png`, `telop1.png`, `gv1.png`,
`gv2.png` y `mercenary_bg14.png`. El mapa de `tools/gfx.py` cubre 13 copias en
archivos y una textura en el ejecutable.

- `common` contiene 14 rótulos. En fabricación se usa «Oficio» (`boot.42ab80`)
  junto a «Herrería» y «Costura». El inventario usa «Objetos». En configuración
  se usa «Opciones» (`boot.42ac6c`).
- `hex_help_0` y `hex_help_1` explican el rompecabezas con «botón Círculo».
- `telop1` reproduce «— Mientras tanto —» del piloto.
- `gv1`, `gv2` y `mercenary_bg14` usan «Victoria Dorada» (`boot.426528`
  y `boot.430908`). Se conservan «Tales of» y el logotipo GV. Los retratos de
  las escenas dejan visible el texto en el centro de la banda.

Se conservan los logotipos, los avisos legales (`lisence.ppt`, logotipo de
Alfa System), las notas manuscritas `cutin_003`/`004` y las kanji decorativas de
fondos y efectos. Las fuentes son las registradas en
[el inventario de licencias](../fonts.md). Los límites del
[inventario gráfico](../re/graphics.md) siguen vigentes.

## Películas

Hay 153 intervenciones subtituladas en seis películas (17 + 25 + 8 + 6 + 42 +
55). Se usaron el guion aprobado y las pistas inglesas como referencia. Las
cuatro primeras líneas de `ev0012` conservan la redacción del piloto con
tiempos nuevos.

Se extrajo el audio ATRAC3+ original de las cuatro películas sin guion con
`tools/pmf_audio.py`. Se cotejaron las 56 intervenciones de esas cuatro
películas con una segunda transcripción local de Whisper large-v3-turbo en
japonés con marcas de tiempo por palabra (`work/es-419/media-check/*.ja.json`).
`ev3002` y `ev3003` se cotejaron contra el guion japonés y el texto aprobado de
`ev3002.*` y `ev3003.*`. Los subtítulos se revisaron de forma independiente y se
corrigieron:

- `ev0012`, intervención 5: «¿O una batalla naval entre países enemigos?».
- `ev2811`, intervención 2: «¡No pienso desaparecer!».
- `ev3003`: tratamiento de usted de Kanonno con Jade, «un erudito» para Janis y
  «¿qué lo trae por aquí?».
- `ev3003`: la tarjeta inicial dibujada dice «Un mes después» (`pmf_sub.py`).

| Película | Intervenciones | Cambios tras el cotejo |
|---|---:|---|
| ev0012 | 17 | La voz empieza cerca de 6 s. Se dejaron las pausas iniciales y se aclaró la réplica sobre los cañones. |
| ev0013 | 25 | Se recuperó la idea de generosidad. El regreso al Árbol del Mundo ahora permanece en pantalla hasta 114,56 s. |
| ev0709 | 8 | Se respetó la pausa antes de revelar que la aldea desapareció, cerca de 28 s. |
| ev2811 | 6 | La amenaza comienza cerca de 5 s. Se distinguieron el rencor del hablante y el odio mutuo de los demás. |

Se descartaron los agradecimientos espurios del reconocedor al final de
`ev0012` y `ev2811`. Se mantuvieron «alguien importante» y «fuga de gas»
por contexto ante homófonos o errores del reconocedor.
En `ev3002` y `ev3003` se consultaron también los diálogos japoneses de
`script/story/`. Se tomó «nuestro recipiente» de `mapShip_f1b.108`.

Además se corrigieron dos entradas aprobadas de texto para unificar el
tratamiento de Luke como embajador: `mapShip_g3.001` y `ev3003.023` pasan a
«embajador». La descripción `boot.430734` («Bonos de finalización») se condensó
a 92 bytes para caber en su ranura original de 96 bytes del ejecutable y evitar
un desbordamiento de página durante la compilación completa.

## Comprobación desde la raíz

Con NumPy, Pillow, FFmpeg y la ISO original disponibles, ejecutar

```powershell
python -X utf8 tools/gfx.py generate --lang es-419
python -X utf8 tools/check_media_es419.py --movies
```

La segunda orden verifica tiempos, ancho, máximo de dos líneas, cuadros
decodificados, tamaño de los PMF y audio ATRAC3+ idéntico. Avisa si una línea
supera 18 caracteres por segundo. Resultado final: 153 intervenciones, 13
texturas de archivo y `common.ppt`; los seis PMF decodifican su número completo
de cuadros (1738, 3821, 1333, 929, 5784 y 6114) y conservan el audio idéntico.
Las texturas tras la compresión y los ASS se guardan en
`work/es-419/media-check/`. Los PMF quedan en `work/es-419/movie/out/`.

## Vista previa en PPSSPP

La ISO de vista previa completa se construye con

```powershell
python -X utf8 tools/build.py --lang es-419 --media-preview
```

Resultado verificado: `build/media_preview_es419.iso`, 1 076 162 560 bytes,
SHA-1 `aa3e0d3840b71eb61f6460fbd99c5aa091260e4b`, 32 011 cadenas en español en
1 639 archivos.

```powershell
python -X utf8 tools/smoke.py build/media_preview_es419.iso
python -X utf8 tools/debug/jump.py setup --lang es-419 --rom build/media_preview_es419.iso
python -X utf8 tools/debug/jump.py go menu_arts menu_equip menu_items menu_tactics menu_status menu_cooking menu_smithing menu_sewing menu_tools menu_quests menu_synopsis menu_monsters menu_spirits menu_guide menu_options --lang es-419 --rom build/media_preview_es419.iso
python -X utf8 tools/debug/jump.py scene gv0102 gv0502 --pages 22 --lang es-419 --rom build/media_preview_es419.iso
python -X utf8 tools/debug/jump.py scene ev0807 --pages 1 --lang es-419 --rom build/media_preview_es419.iso
python -X utf8 tools/debug/media_es419.py
```

- Arranque en frío: `exit 0` en 4,7 s.
- 15 menús alcanzados, incluido `menu_spirits`; capturas en
  `work/qa/es-419/media_preview_es419/jump/`.
- `gv0102` y `gv0502` (22 páginas) muestran «Victoria Dorada» y diálogo en
  español; `ev0807` muestra «— Mientras tanto —».
- `debug/media_es419.py` reprodujo las seis películas por la ruta del video
  inicial y mostró las tarjetas de textura `hex_help_0`, `hex_help_1` y
  `mercenary_bg14`.
- En esta pasada `jump.py setup` guardó `debugroom`, `hall` y `talk` pero se
  interrumpió en el intento de la mazmorra por el cuelgue conocido de `bst020`
  (`docs/re/debug.md`); las pruebas de medios usan el estado `hall`.
- La [hoja de subtítulos](fase5-subtitulos.png) muestra una captura de las 56
  intervenciones de las cuatro películas sin guion en orden de película. La
  [hoja de gráficos](fase5-graficos.png) reúne el menú de herrería, el rótulo
  de `ev0807`, los fondos de `gv0102`/`gv0502`, las dos ayudas de la tablilla,
  la tarjeta de mercenario y la ilustración de `ev0013`.

## Eventos, diálogo final y tablilla

La [hoja de eventos](fase5-eventos.png) muestra las seis películas con
subtítulos, el diálogo posterior al final y la pantalla de la tablilla, ya con
texto en español.

- `jump.py scene ev3002 ev3003 --pages 100 --texts` recorrió los dos guiones
  finales. Aparecieron las 36 entradas de `ev3002` y las 42 de `ev3003` en
  español; las dos entradas con `○○` se dibujaron con el nombre de prueba
  «Jugador». Se resolvió el pendiente anterior, que mostraba `ev3002.000` en
  japonés porque la vista previa se había compilado antes de terminar la
  fase 4.
- `jump.py go menu_spirits` muestra la tablilla de la cueva de Amer con los
  espíritus y las indicaciones en español.
- Las texturas de ayuda de la tablilla y la tarjeta 14 se validaron en
  `cards/` mediante la ruta de reemplazo de textura de `ev0807`; no se alcanzó
  la ayuda desde el cofre verde ni la tarjeta 14 por la ruta normal de EXTRA,
  que requiere partida/red.
- No se hizo una escucha humana continua ni un recorrido completo desde una
  partida nueva. La publicación se autorizó después de esta fase.

## Corrección de reproducción de películas en PSP (2026-12-30)

La versión inglesa 1.1 corrigió el fallo de hardware que cortaba las películas
subtituladas. La misma lógica se aplicó a esta rama: `pmf_sub.py` recompone la
codificación con un cuadro de referencia, sin predicción ponderada, con
marcas de tiempo de imagen y relleno de ceros, y reconstruye el índice de
cuadros de cada GOP. `romdiff.py` comprueba ahora ese índice y rechaza cambios
en audio, cabeceras o ubicaciones de paquetes.

Se reconstruyeron los seis PMF españoles con `check_media_es419.py --movies`:
19 719 cuadros decodificados en total, audio ATRAC3+ idéntico y la tarjeta
«Un mes después» conservada en `ev3003`. La ISO completa
`build/tow_rm2_es419.iso` (SHA-1 `c1708f8dfd4835b37863abf9278d4f4c691ce762`)
pasó `check.py`, `romdiff.py` (6 películas reemplazadas, 7 originales y 19 719
cuadros indexados) y `smoke.py`. Falta confirmar la reproducción en una PSP
real; no se publicó un paquete 1.1 en español.
