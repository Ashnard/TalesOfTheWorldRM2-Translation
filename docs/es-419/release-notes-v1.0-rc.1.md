# Español latinoamericano · Primera candidata a la versión 1.0 · v1.0-rc.1

Prueba privada de **Tales of the World: Radiant Mythology 2** para PSP, basada en `6399ed3` de la rama `es`. Ambas versiones siguen sin publicarse. No redistribuyas los paquetes.

## Archivos locales

| Archivo | Bytes | SHA-1 | SHA-256 |
|---|---:|---|---|
| `TalesOfTheWorldRM2_ES419_v1.0-rc.1.zip` | 79060755 | `9ffd038dd21d0c0b1f20f7666421148a2c1fc01d` | `0a8ce1aa687f77ff866a001da0b6814a1760822db2766a9c2589b815cdc54cf0` |
| `TalesOfTheWorldRM2_ES419_v1.0-rc.1.xdelta` | 79054829 | `f3f6b257d5a6b2368588ca58b684540b589e983c` | `234b74050e493bab41c313fd1172b8b987403aea4b93656f9aa35c1408a73d74` |

El ZIP contiene únicamente el parche xdelta3 y la guía en español. Se comprobó que el parche incluido coincide con el archivo independiente y reproduce la ISO de la RC1 byte por byte sobre la ISO japonesa limpia. La auditoría no encontró datos originales en el parche.

## Requisitos y verificación

- ISO japonesa original limpia (`ULJS00175` v1.01): 1 066 598 400 bytes, CRC32 `9B3ED950`, MD5 `d9d7e0b0c0362a365f08e68163265a77`, SHA-1 `02ca9a344c7e76d080bc110aaad9447248bbf220`.
- xdelta3 (probado con 3.1.0) y PPSSPP (probado en headless `qa-4`; no se probó en PSP real).
- Comando de instalación:

```powershell
xdelta3 -d -B 1066598400 -s "Tales of the World Radiant Mythology 2 (JPN).iso" TalesOfTheWorldRM2_ES419_v1.0-rc.1.xdelta tow_rm2_es419.iso
```

- ISO parcheada `tow_rm2_es419.iso` — 1 076 158 464 bytes, CRC32 `57B21B67`, MD5 `ec7a669b82ec8b6e9e1f4765ba950608`, SHA-1 `aaa485e33578bf278a4f1ef5b5f7ec168a9ccb80`.

## Qué probar en la RC1

Compara las estadísticas del equipo y de la tienda con valores de cuatro cifras. Revisa los nombres de las recetas de Armaduras e Insumos, las cantidades de dos dígitos, las artes largas y los cuatro oficios a 100.00. Si encuentras un problema, incluye una captura, los pasos y la versión del emulador.

## Contenido de la traducción

- **32 018 identificadores de texto** (32 011 aprobados y 7 conservados con motivo): historia, skits, misiones, concurso, PNJ, mapas, menús, objetos, artes, títulos, enemigos, tutoriales, sistema y créditos.
- Texturas localizadas en `locales/es-419/gfx/` y subtítulos en español incrustados en las seis películas con voz.
- Nombres y términos de *Tales* en español latinoamericano neutro; se conservan logotipos, avisos legales y canción de apertura original.

## Pruebas y alcance

- Controles estáticos limpios (`tools/check.py`, `batches.py check --lang es-419 --complete`, `fit.py check --lang es-419 --complete`).
- Se verificaron las 27 aperturas de capítulo y las 133 hojas visuales de la RC1. Pasaron 132. La única incidencia corresponde al contador del Bestiario. La revisión incluye tres comparaciones nuevas en la tienda.
- La RC1 pasó el arranque y las pruebas de 21 rutas de menús. PPSSPP alcanzó 66 de 67 escenas en el recorrido general. La preparación del inventario falló por la sincronización del depurador y `menu_items` pasó al repetirla por separado.
- El paquete privado se generó con una excepción temporal para correcciones de menús. La revisión visual posterior se ejecutó sin excepciones. Antes de distribuir el parche hay que corregir el contador, verificarlo y repetir el empaquetado.

## Limitaciones conocidas

- **Bestiario** · En las dos páginas de datos de un monstruo se recorta «Derrotados» en el contador inferior izquierdo (`full/monster_page`, `boot.429578`). «Bajas» cabe en ambas páginas en la prueba en memoria. La RC1 conserva «Derrotados».

- Las 46 revisiones de historia están vigentes. Al revisar los tutoriales y la guía detectamos que discrepan sobre si se puede contratar a un mercenario exactamente diez niveles por encima del jugador. El original japonés también difiere. Se mantienen ambas cifras hasta comprobar el límite en el juego.

- Solo probado en PPSSPP headless; no en PSP real ni otro emulador. La fuente de PPSSPP puede variar ligeramente el espaciado en hardware real.
- El cuelgue raro de carga con `bst020` y el fallo del salto de depuración al capítulo 28 pertenecen al original o a la herramienta de depuración.
- El diálogo de guardado de la firmware PSP sigue en inglés.
- Sin partida completa de principio a fin ni escucha humana del audio; no se probaron entradas de sinopsis bloqueadas, categorías de equipo vacías en el estado de depuración ni funciones en línea.
- Detalle completo en `docs/es-419/fase6.md` y `docs/es-419/fase7.md` del repositorio (rama `es`).

## Créditos y licencia

Proyecto de fans sin ánimo de lucro, realizado con asistencia de IA. Herramientas bajo licencia MIT (`LICENSE`). El juego y sus contenidos pertenecen a sus respectivos titulares. El proyecto no está afiliado a Bandai Namco. La candidata inglesa está en `main`.
