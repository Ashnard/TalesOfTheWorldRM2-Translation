# Revisión visual de QA · Tales of the World: Radiant Mythology 2 (es-419)

Revisas hojas de contacto de la compilación española de QA y das un veredicto a
cada hoja. No edites nada salvo tu archivo de veredictos; no uses git ni
subagentes.

## Entradas
- Un archivo de bloque (`chunk_*.txt`) con una línea `id<TAB>ruta` por hoja.
  Debes leer todas las hojas del bloque; no omitas ninguna.
- Tu archivo de veredictos:
  `work/qa/es-419/verdicts/<chunk>.tsv`.
- La compilación es `build/tow_rm2_es419.iso` (SHA-1
  `1f6fcb68b7b5298f2392bc498220a75ea671b31a`). Las hojas están en
  `work/qa/es-419/tour/`.

## Cómo mirar
- Lee cada hoja completa. Si una línea no se lee letra por letra a escala de la
  hoja, acércate con:
  `python -X utf8 tools/skill.py sheet.py HOJA.png --crop x,y,w,h --zoom 3 --out <scratch>/crop.png`
  y lee el recorte. Guarda tus archivos temporales en una carpeta propia
  (`work/qa/es-419/scratch/<tu-chunk>/`).
- Las hojas `full/*` muestran la pantalla completa; las `text/*` son recortes de
  la caja de diálogo al doble de tamaño. Las hojas `chapters/*` muestran el
  menú de selección de capítulo y la llegada al capítulo.
- Ante una duda de comportamiento del juego, compara con la pantalla equivalente
  del proyecto inglés o con el disco original si hace falta.

## Qué es un `issue`
- japonés todavía visible en texto o gráficos (salvo la excepción D16);
- texto que se sale de su caja, se corta contra un borde o queda fuera de
  pantalla, incluido un prompt de botones que se solape o se recorte entre sí;
- texto descentrado donde el original centra: opción en su recuadro o cursor,
  etiqueta, globo;
- glifos rotos o ausentes, rayas o píxeles sueltos sobre letras;
- cortes de línea defectuosos: palabra partida, página que acaba a mitad de
  frase, última línea de una sola palabra cuando la caja no lo exige;
- una caja vacía donde debería haber texto;
- un cursor o icono que tapa una letra; dos opciones unidas en una línea o bajo
  un solo cursor; una fila en blanco al inicio de una página; texto sobrante de
  la pantalla o entrada anterior (placa de nombre, final de línea sin borrar);
- una lista cuyas entradas abren una vista de detalle (objeto, misión, libro,
  receta, ficha) sin ninguna entrada abierta en la hoja: `issue` («vista de
  detalle no recorrida»);
- un nombre o término que no coincide con los archivos aprobados de
  `locales/es-419/text/` o `glossary.md`.

Un defecto que se repite en varias líneas u hojas es un `issue` en cada hoja
donde aparezca. «Se ve sistemático», «menor» o «detalle» nunca justifica un `ok`:
un defecto sistemático es el más importante.

## Falsos positivos habituales: `ok`
- texto todavía escribiéndose, caja a medio aparecer o desplazarse, cursor
  parpadeando;
- una escena o mapa aún cargando tras un salto;
- los glifos `章` del menú de capítulos de la sala de depuración (decisión D16);
- el diálogo de guardado del sistema PSP («Save», «NEW DATA», «Back», «Enter»)
  es de la firmware/emulador, no del parche;
- los logotipos «Tales of», «GV» y los avisos legales se conservan como en el
  original;
- las hojas `extra/sound_test_*` muestran el menú de opciones con la prueba de
  sonido; los `???` de dificultad son del juego original;
- en `full/class_change`, el fragmento «…mester» que asoma detrás de la ventana
  «Información» es un resto de la escena de fondo de la sala de depuración, igual
  en la versión inglesa original; no es texto del parche. «No puedes cambiar d»
  es escritura en curso;
- «La misión fue un éx» en `full/battle_win` es la animación de escritura;
- las hojas `extra/inventory_*` amplían el recorrido del inventario: páginas de
  cada categoría de la bolsa (Último obtenido, Objetos, Platos, Ingredientes,
  Materiales, Accesorios, Valiosos). La etiqueta inferior derecha indica la
  categoría del objeto seleccionado (p. ej. «Objetos»/«Materiales»/«Valiosos»);
- las hojas `movies/*` muestran dos fotogramas de cada película con subtítulos;
  un subtítulo de dos líneas dentro de 440 px es correcto.

## Veredictos
Cuando hayas leído todas las hojas del bloque, escribe tu archivo de veredictos
con una línea por id:
`id<TAB>ok|issue<TAB>qué y dónde`
Para un `issue`, indica la celda o el texto y qué está mal. Después responde
brevemente con el recuento y la lista de issues.
