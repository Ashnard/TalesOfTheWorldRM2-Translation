# Español latinoamericano · Primera candidata a la versión 1.0 · v1.0-rc.1

**Versión de prueba. No es la versión final.** [Descarga la RC1 en español](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/releases/tag/v1.0-rc.1-es-419). El ZIP público incluye la guía actualizada y el parche probado con «Bajas» en el Bestiario.

## Sumas de verificación

| Archivo | Bytes | SHA-1 | SHA-256 |
|---|---:|---|---|
| `TalesOfTheWorldRM2_ES419_v1.0-rc.1.zip` | 79060545 | `311ac0036ca52ff08745c426353e5b614902efba` | `c20fe7c2f37c84c4c41595d9b7fcd541b984373735f67640a280020d4065bf79` |
| `TalesOfTheWorldRM2_ES419_v1.0-rc.1.xdelta` | 79054841 | `68c9f57b1996124c7f7e4cfacbf81329ef75801c` | `c89ef92a7f64778e360801c071267b9c256d7269be6ff1c7c1210fbaefe8b28c` |

El ZIP contiene únicamente el parche xdelta3 y la guía en español. Se comprobó que el parche incluido coincide con el archivo independiente y reproduce la ISO de la RC1 byte por byte sobre la ISO japonesa limpia. La auditoría no encontró datos originales en el parche.

## Requisitos y verificación

- ISO japonesa original limpia (`ULJS00175` v1.01): 1 066 598 400 bytes, CRC32 `9B3ED950`, MD5 `d9d7e0b0c0362a365f08e68163265a77`, SHA-1 `02ca9a344c7e76d080bc110aaad9447248bbf220`.
- xdelta3 (probado con 3.1.0) y PPSSPP (probado en headless `qa-4`; no se probó en PSP real).
- Comando de instalación:

```powershell
xdelta3 -d -B 1066598400 -s "Tales of the World Radiant Mythology 2 (JPN).iso" TalesOfTheWorldRM2_ES419_v1.0-rc.1.xdelta tow_rm2_es419.iso
```

- ISO parcheada `tow_rm2_es419.iso` — 1 076 158 464 bytes, CRC32 `1E8359EB`, MD5 `6c2dfe47c258a88f306153ab1cce1430`, SHA-1 `dd653b8acb0d29277916d7f961b4aea4815b8f3f`.

## Qué probar en la RC1

Compara las estadísticas del equipo y de la tienda con valores de cuatro cifras. Revisa los nombres de las recetas de Armaduras e Insumos, las cantidades de dos dígitos, las artes largas y los cuatro oficios a 100.00. Si encuentras un problema, incluye una captura, los pasos y la versión del emulador.

## Contenido de la traducción

- **32 018 identificadores de texto** (32 011 aprobados y 7 conservados con motivo): historia, skits, misiones, concurso, PNJ, mapas, menús, objetos, artes, títulos, enemigos, tutoriales, sistema y créditos.
- Texturas localizadas en `locales/es-419/gfx/` y subtítulos en español incrustados en las seis películas con voz.
- Nombres y términos de *Tales* en español latinoamericano neutro; se conservan logotipos, avisos legales y canción de apertura original.

## Pruebas y alcance

- Controles estáticos limpios (`tools/check.py`, `batches.py check --lang es-419 --complete`, `fit.py check --lang es-419 --complete`).
- **Bestiario** · El contador inferior izquierdo ahora dice «Bajas» (`boot.429578`). Se verificó en PPSSPP que el texto se ve completo y separado del número en las páginas de estadísticas y objetos de la ISO corregida.
- La RC1 pasó el arranque y las pruebas de 21 rutas de menús. PPSSPP alcanzó 66 de 67 escenas en el recorrido general. La preparación del inventario falló por la sincronización del depurador y `menu_items` pasó al repetirla por separado.
- Las 133 hojas visuales están aprobadas. Se volvió a capturar `full/monster_page` en la ISO corregida. Para el empaquetado se conservaron las otras 132 aprobaciones de la RC1 anterior, incluidas las 27 aperturas de capítulo, mediante una excepción limitada a esta ISO.

## Limitaciones conocidas

- Las 46 revisiones de historia están vigentes. Al revisar los tutoriales y la guía detectamos que discrepan sobre si se puede contratar a un mercenario exactamente diez niveles por encima del jugador. El original japonés también difiere. Se mantienen ambas cifras hasta comprobar el límite en el juego.

- Solo probado en PPSSPP headless; no en PSP real ni otro emulador. La fuente de PPSSPP puede variar ligeramente el espaciado en hardware real.
- El cuelgue raro de carga con `bst020` y el fallo del salto de depuración al capítulo 28 pertenecen al original o a la herramienta de depuración.
- El diálogo de guardado de la firmware PSP sigue en inglés.
- Sin partida completa de principio a fin ni escucha humana del audio; no se probaron entradas de sinopsis bloqueadas, categorías de equipo vacías en el estado de depuración ni funciones en línea.
- Detalle completo en `docs/es-419/fase6.md` y `docs/es-419/fase7.md` del repositorio (rama `es`).

## Créditos y licencia

Proyecto de fans sin ánimo de lucro, realizado con asistencia de IA. Herramientas bajo licencia MIT (`LICENSE`). El juego y sus contenidos pertenecen a sus respectivos titulares. El proyecto no está afiliado a Bandai Namco. La candidata inglesa está en `main`.
