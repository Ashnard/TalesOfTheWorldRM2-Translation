# Fase 6 · QA en emulador

## Resultado

Completada sobre la compilación española `build/tow_rm2_es419.iso`
(SHA-1 `1f6fcb68b7b5298f2392bc498220a75ea671b31a`):

- arranque correcto: `tools/smoke.py` termina con código 0 y llega a la
  primera caja de texto;
- controles estáticos limpios: `tools/check.py`,
  `batches.py check --lang es-419 --complete` (32 018 ID: 32 011 `approved`,
  7 `kept`, 0 `draft`/`pending`) y
  `fit.py check --lang es-419 --complete` salen con 0;
- recorrido de 64 escenas: `jump.py regen --texts` alcanzó 64/64 escenas
  sobre la ISO final y guardó capturas y `texts.json` por escena;
- 27 aperturas de capítulo (1, 4–24, 26–30): 27/27 con captura de llegada;
- QA visual propio: `work/qa/es-419/manifest.tsv` con 130 hojas
  (`work/qa/es-419/tour/`) y sus veredictos en
  `work/qa/es-419/verdicts/`; cero hojas pendientes u obsoletas para la
  compilación final (`qa_gate.py check` pasa);
- errores corregidos y recomprobados en la ISO final: 162 entradas de texto
  (interfaz, tácticas, nombres largos y 5 recaps condensados), 71 recaps
  re-aprobados y 130 hojas de QA con veredicto vigente `ok`;
- cobertura real registrada en `docs/es-419/coverage.json` y
  `work/qa/es-419/coverage_unseen.tsv`: 1821 de 32 018 ID con al menos una
  línea completa dibujada en pantalla en 67 registros de texto; el resto son
  textos aprobados y revisados solo como texto (no se declaran vistos).

## Compilación y estados

- ISO: `build/tow_rm2_es419.iso`, SHA-1 `1f6fcb68b7b5298f2392bc498220a75ea671b31a`.
- `python -X utf8 tools/build.py --lang es-419` (32 011 cadenas en 1 639
  archivos).
- `python -X utf8 tools/smoke.py`: `exit 0`, `final yes` (primera caja de
  texto).
- `python -X utf8 tools/debug/jump.py setup --lang es-419 --rom build/tow_rm2_es419.iso`
  y `jump.py regen --texts --lang es-419 --rom …`: 64/64 escenas.
- `work/es-419/run_chapters.py`: 27/27 capítulos.
- `work/es-419/run_soundtest.py`: 32 capturas (prueba sonora, 4 hojas).
- `work/es-419/run_inventory_evidence.py`: 29 capturas nuevas que recorren
  todas las categorías no vacías de la bolsa (Último obtenido, Objetos,
  Platos, Ingredientes, Materiales, Accesorios, Valiosos), 7 hojas.
- `work/es-419/test_synopsis.py`: lista de sinopsis/recap con entradas 1–24
  disponibles, desplazamiento y apertura del recap; 2 hojas de estrés.
- `work/es-419/stress_boxes.py`: diálogo largo real pre-envuelto por el juego;
  1 hoja (`stress/long_dialogue.png`).
- `work/es-419/probe_save.py`: flujo de guardado completo hasta «Save
  completed» (ranura de 509 KB, «Vestíbulo», 0:04); 1 hoja
  (`stress/save_flow.png`).

## Manifiesto y revisión visual

- Manifiesto: `work/qa/es-419/manifest.tsv` (130 hojas, todas ligadas a la
  ISO final con `qa_gate.py init --build`).
- Hojas: 130 en `work/qa/es-419/tour/` (full, text, gfx, movies, chapters,
  extra, stress).
- Veredictos: `work/qa/es-419/verdicts/*.tsv`; cada hoja tiene veredicto
  vigente `ok` o `fixed`; las hojas cuyo píxel no cambió conservan su
  veredicto anterior (sellado por hash en el manifiesto); las hojas
  cambiadas o nuevas se volvieron a revisar con subagentes independientes en
  dos rondas (77 hojas y, tras los últimos ajustes, 8 hojas de la ISO final).
- `python -X utf8 tools/skill.py qa_gate.py check work/qa/es-419/manifest.tsv work/qa/es-419/verdicts`
  termina con código 0: 130 hojas, 0 sin veredicto, 0 no `ok`, 0 obsoletas;
  `manifest.tsv.build` apunta a la ISO final.

La revisión visual se hizo en PPSSPP headless; las hojas `full/*` muestran la
pantalla completa, `text/*` recortes de cajas de diálogo, `chapters/*` las
llegadas de capítulo, `movies/*` fotogramas con subtítulos, `gfx/*` las
texturas localizadas y `extra/*` las rutas ampliadas (prueba sonora,
inventario).

## Comprobaciones por área

- **Inventario:** categorías de la bolsa recorridas y revisadas; se
  encontraron y corrigieron choques de cantidad con nombres largos en
  Objetos, Platos, Materiales, Accesorios y Valiosos, además de la categoría
  Último obtenido que mezcla objetos recientes. Las hojas nuevas
  `extra/inventory_*` muestran todas las categorías y páginas.
- **Tienda:** `full/shop_weapon`, `full/shop_item`, `full/shop_grade`; se
  corrigieron los títulos de menú recortados y las filas de botones que
  desbordaban; las listas de precios y la confirmación de compra quedan
  dentro de pantalla.
- **Arena:** `full/arena`; encabezados de columna (`Ley`, `Máx`),
  título de panel (`Info objetivo`, `Reglas`, `Marcas`), valor de regla `-`
  y prompts (`Página`, `OK`, `Salir`) corregidos y revisados.
- **Tácticas:** `full/menu_tactics`, `full/tactics_list`; nombres recortados
  `Combate libre`→`Pelea libre`, `A toda potencia`→`Al máximo`,
  `Cuerpo a cuerpo`→`Cercano`; el diálogo de la quête lateral que cita los
  nombres se actualizó para concordar.
- **Nombres largos:** barrido de todos los nombres de objeto/receta que se
  muestran en las listas de dos columnas de la bolsa (límite real ~196
  unidades frente al límite genérico 230 de fichas/tiendas). Se acortaron
  107 entradas `item_name` y 4 copias `arte_name` (64 nombres únicos, con sus
  duplicados de lectura), incluidas botellas, platos, materiales, accesorios,
  conjuntos de equipo y objetos clave de música; también se ajustaron los
  títulos de misión y la frase de guía que citan esos objetos.
- **Variables y códigos:** `tools/check.py` y `text.py test` sin problemas;
  en los 67 registros de texto renderizado de la gira no queda ningún código
  `%s`, `%d`, `$X` sin sustituir; los recuentos de misión, precios, horas y
  estadísticas se muestran ya resueltos en las capturas. El prefijo de efecto
  de objeto `Para todo el grupo: ` se truncaba en un búfer de 14 bytes del
  juego (`Para todo el g` + efecto); se sustituyó por `Grupo entero: `
  (14 caracteres con espacio final) y se comprobó en `full/menu_items`
  («Grupo entero: HP +5％»).
- **Guardado:** `stress/save_flow.png` y sonda `probe_save.py`; guardado
  real correcto. El diálogo de la firmware PSP (`Save`, `NEW DATA`, etc.)
  sigue en inglés porque pertenece al emulador/firmware.
- **Sinopsis:** `stress/synopsis.png` y `synopsis_2.png`; desplazamiento por
  las entradas disponibles y apertura del recap; tras corregir el corte de
  línea a 25 caracteres del lector, los recaps se ven sin huecos dentro de
  palabras y sin desbordes.
- **Textos en escena:** los 64 escenarios y las 27 aperturas usan los textos
  aprobados; los registros de texto no contienen japonés salvo los glifos
  `章` del menú de depuración de capítulos (excepción D16) y los rótulos
  `???` de dificultad originales.

## Errores encontrados y corregidos

Todas las correcciones se revisaron con el flujo de aprobación independiente
(`work/es-419/fase4/tasks/fix6_*`, `verdicts/fix6_*`, `approve.py`), con
hashes de revisión válidos; el detalle está en `work/es-419/fase6/fixes_plan.json`.
En total se modificó el texto de 162 entradas en 20 archivos de
`locales/es-419/text/`: 40 de interfaz/prompts/táctica, 6 de
diálogo/elección/guía/títulos de misión, 111 de nombres de objeto/receta y 5
recaps condensados; además se regeneraron los hashes de revisión de los 66
recaps restantes sin cambiar su texto (71 recaps re-aprobados en total), de
modo que el repositorio toca 28 archivos de locale.

### Interfaz, prompts y táctica (40 cambios)

| Antes | Después | Dónde |
|---|---|---|
| `Puntos de grado` | `Puntos grado` | barra lateral de menús (cortada a `Puntos de gra`) |
| `Grado necesario` | `Grado mínimo` | cabecera de cambio de clase |
| `Regla` | `Tipo` → `Ley` | encabezado de lista de arena (recorte de `o`; se cambió a `Ley` tras la re-revisión) |
| `Cupo` | `Máx` | encabezado de lista de arena |
| `Ficha del objetivo` | `Info objetivo` | panel de arena |
| `Reglas de misión` | `Reglas` | panel de arena |
| `Registros` | `Marcas` | panel de arena |
| `Pasar hoja` / `Pasar página` | `Página` | prompts de arena y menús |
| `Aceptar` | `OK` | prompts de botón de 128×24 (arena, batallas) |
| `Volver` | `Atrás` | prompts de botón de 256×24 (menús, tienda, almacén) |
| `Volver` (128×24) | `Salir` | prompt de arena/batallas (el borde derecho recortaba la `s` de `Atrás`) |
| `No` (regla de arena) | `-` | valor de la columna `Ley` en la lista de misiones |
| `Al instante` | `Ahora` | opción de ritmo de texto (menú de opciones y prueba sonora) |
| `Combate libre` | `Pelea libre` | nombre de táctica |
| `A toda potencia` | `Al máximo` | nombre de táctica |
| `Cuerpo a cuerpo` | `Cercano` | nombre de táctica |
| `Repetir misiones` | `Repetir misión` | tablero y contador de encargos |
| `Misiones probadas` | `Probadas` | panel de encargos |
| `Cambiar datos` | `Datos` | tablero/contador y pantallas con la misma etiqueta |
| `Dificultad` | `Rango` | etiqueta de tablero de encargos |
| `Objetivo` | `Blanco` | etiqueta de tablero de encargos |
| `Compañero` | `Aliado` | etiqueta de tablero de encargos |
| `Comprar por categoría` | `Comprar por tipo` | menú de tienda de objetos |
| `Canjear por categoría` | `Canjear por tipo` | menú de canje |
| `Elegir objeto` | `Elegir` | prompt de tienda |
| `Elegir cantidad` | `Cantidad` | prompt de tienda |
| `Descartar` | `Tirar` | prompt de inventario |
| `Cambiar control` | `Cambiar` | prompt de artes |
| `Activar arte` | `Usar arte` | prompt de artes |
| `Configurar` | `Fijar` | prompt de artes |
| `Guía de mercenarios` | `Mercenarios` | lista de guía (flecha pegada a la `s`) |
| `Cubierta` | `Piso` | placa de zona del menú de piso y etiqueta asociada |
| `Para todo el grupo: ` | `Grupo entero: ` | prefijo de efecto de objeto (búfer de 14 bytes) |

### Diálogo, elección, guía y títulos de misión (6 cambios)

- `¿Era el encargo de los animales, no?` → `¿Era el encargo de los animales?`
  (opción de elección recortada en `full/choice`).
- Las dos líneas de `sq009_02_007` que citan las tácticas ahora dicen
  `Pelea libre`, `Al máximo` y `Cercano`.
- La guía que citaba `Botella de anulación` ahora cita `Botella anuladora`.
- Los títulos de misión `Hoja de Puri pequeño` y `Sangre murciélago` siguen
  los nombres corregidos de los objetos.

### Nombres largos de objetos y recetas (64 nombres, 111 entradas)

Se acortaron los nombres que superaban el ancho útil de las listas de dos
columnas de la bolsa (objetivo ≤194 unidades; los duplicados de lectura y las
copias de receta quedaron idénticos):

- **Platos:** `Ensalada verde`, `Papa y mantequilla`, `Sorbete albahaca`.
- **Materiales:** `Broche ópalo/amatista/granate/aguamarina/esmeralda/rubí/zafiro/gibeón`,
  `Agua de calamidad`, `Aguamarina bruta`, `Lámpara de rosa`.
- **Accesorios:** `Brazalete curativo`.
- **Conjuntos de equipo:** `Equipo espadachín`, `Equipo hoja mágica`,
  `Equipo 2 espadas`, `Equipo ladrón noble`, `Equipo hechicero`,
  `Equipo sacerdote`, `Equipo gladiador`.
- **Objetos clave de música:** `Pelea 1/2 - Shiina`, `Pelea 1/2 - Sakuraba`,
  `Final 1/2 - Shiina`, `Elegir sonido`, `Elegir final 1/2`.
- **Consumibles:** `Botella anuladora`, `Botella llameante`.
- **Materiales de monstruo:** `Almohadilla pétrea`, `Semilla Ent nevado`,
  `Sangre murciélago`, `Colmillo Elenossus`, `Trozo gárgola`,
  `Púa abeja asesina`, `Hoja Puri pequeño`, `Bulbo mandrágora`,
  `Lengua Gekogeko`, `Tentáculo Rockle`, `Trozo viento 10`, `Trozo origen 10`,
  `Trozo oscuridad 1–9`, `Trozo Espíritu 1–10`.

### Sinopsis/recap: límite real de 25 caracteres por línea

La revisión ampliada de `stress/synopsis` y `stress/synopsis_2` detectó que el
lector de recaps del juego introduce un hueco visible después del carácter 25
de cada línea (p. ej. `sobr e`, `en  la`, `d el`). `tools/es419.py` ahora
envuelve las líneas de `recap` a ≤25 caracteres (manteniendo el salto final
que necesita el búfer del juego). Cinco recaps superaban entonces el límite de
128 líneas y se condensaron sin perder hechos: `recap.ep38.1` (147→127
líneas), `recap.ep52.1` (137→125), `recap.ep53.1` (138→127),
`recap.ep59.1` (144→127) y `recap.ep70.1` (130→127). Se validaron las 71
entradas `recap` con `check_verdict.py`, se regeneraron sus hashes y se
re-revisaron las dos hojas de sinopsis en la ISO final.

### Falsos positivos documentados (sin cambio)

- `full/class_change`: el fragmento `…mester` detrás de la ventana
  «Información» es un resto de la escena de fondo de la sala de depuración,
  idéntico en la versión inglesa original; no es texto del parche. «No puedes
  cambiar d» y «La misión fue un éx» son animaciones de escritura.
- `full/chapter_1`/`full/chapter_30`: glifos `章` del menú de capítulos de la
  sala de depuración (decisión D16).
- `stress/save_flow`: diálogo de guardado de la firmware PSP en inglés.
- Logotipos, avisos legales y canción inicial conservados del original.
- `???` de dificultad y pistas de música en inglés de la prueba sonora:
  cadenas originales del juego.

## Cobertura real del español y brecha inglesa

La gira inglesa registró 689 ID mostrados y dejó 31 329 con exención
(`docs/text_unshown.tsv`), sin distinguir qué se veía realmente en pantalla.
Para el español se midió la cobertura real con `work/es-419/coverage.py`:
se leyeron 67 registros `texts.json` (64 escenas + prueba sonora + sinopsis +
inventario ampliado) y se normalizaron las cadenas dibujadas; un ID cuenta
como **visto en pantalla** solo si al menos una de sus líneas renderizadas
completas aparece en esos registros.

- Vistos en pantalla: **1821 / 32 018** (5,7 %).
- Revisados solo como texto (aprobados/kept, no vistos en la gira):
  **30 197**; no se presentan como vistos ni se cubren con una exención
  global. La lista completa con grupo y primera línea está en
  `work/qa/es-419/coverage_unseen.tsv`.
- La diferencia con la cifra inglesa no es una reutilización de aprobaciones:
  la gira española añadió rutas que la inglesa no midió (prueba sonora,
  sinopsis, inventario por categorías y estrés de cajas) y el cálculo cuenta
  líneas completas realmente registradas; aun así, la mayor parte del guion
  (13 575 líneas de diálogo, 4 698 textos de ventana, etc.) no se recorre en
  una gira de escenas y queda declarada como revisada solo en texto.

Principales grupos vistos/total: `item_name` 470/3022, `item_text` 165/2027,
`own` 175/1525, `field_256x24_12` 104/152, `field_128x24_12` 60/61,
`field_192x24_12` 34/37, `credits` 133/378, `quest_client` 120/474,
`guide_title` 67/186, `tactic_name` 6/57, `recap` 24/71, `choice` 7/306,
`enemy_name` 38/233, `dialogue` 42/13575, `window` 2/4698.

Limitaciones de la medida: `texts.json` lo escribe el gancho de texto de
`jump.py`; una línea que el juego componga fuera de la tabla de cadenas o que
solo aparezca en una ruta no recorrida no se cuenta como vista. Por eso las
cifras son un mínimo comprobado, no una garantía de cobertura total.

## Pantallas y plataformas sin probar (explícito)

- **Plataforma:** solo PPSSPP headless en Windows; no se probó en PSP real,
  ni en PPSSPP con GPU Vulkan/Direct3D, ni en otro emulador. La fuente de
  PPSSPP es un sustituto de la de PSP: pueden existir diferencias de ancho de
  glifo no apreciables aquí (se dejó margen en los ajustes).
- **Guardado:** el diálogo del sistema de guardado de PSP es de la firmware y
  no se tradujo; se probó una ranura en la sonda de guardado, no todas.
- **Sinopsis:** solo se recorrieron las entradas disponibles en el estado de
  QA (1–24); las entradas bloqueadas/no desbloqueadas no se probaron.
- **Bolsa:** las categorías de equipo Armas/Cuerpo/Cabeza/Cara/Manos/Pies/
  Escudo estaban vacías en el estado de depuración (0/0); los nombres de
  equipo se revisaron en tienda/equipamiento y por ancho estático, no en una
  lista de bolsa con equipo real.
- **Tácticas:** se comprobaron los nombres corregidos y el menú con la
  táctica por defecto; no se recorrió cada combinación de acciones
  prioritarias en pantalla (sí se revisó su texto y ancho).
- **Arena y combate:** se probaron los paneles de misión, ficha, reglas,
  resultados y prompt; no se jugó una misión completa de principio a fin ni
  todos los niveles de dificultad.
- **Música/voces:** no hubo escucha humana; se comprobaron fotogramas de
  subtítulos, mezcla de audio de los PMF y que los archivos de audio son
  idénticos al original (fase 5).
- **Prueba sonora:** se capturaron las pistas 32–86 de la lista de selección;
  no se probó la reproducción completa de cada pista.
- **Contenido de historia:** no se hizo una partida nueva completa; se usaron
  los estados de QA, la gira de 64 escenas y las 27 aperturas de capítulo.
  Los textos no vistos en pantalla quedan declarados como revisados solo como
  texto.
- **Otras rutas:** creación de personaje, cocina, herrería, costura,
  biblioteca, monstruos, espíritus, gremio y menús de guardado se cubrieron
  con la gira y revisión de hojas, pero no con una partida jugada de principio
  a fin. No se probaron funciones en línea ni descargas (no disponibles en
  este emulador).

## Reproducción

```powershell
python -X utf8 tools/build.py --lang es-419
python -X utf8 tools/smoke.py
python -X utf8 tools/debug/jump.py setup --lang es-419 --rom build/tow_rm2_es419.iso
python -X utf8 tools/debug/jump.py regen --texts --lang es-419 --rom build/tow_rm2_es419.iso
python -X utf8 work/es-419/run_chapters.py
python -X utf8 work/es-419/run_soundtest.py
python -X utf8 work/es-419/run_inventory_evidence.py
python -X utf8 work/es-419/test_synopsis.py
python -X utf8 work/es-419/stress_boxes.py
python -X utf8 work/es-419/probe_save.py
python -X utf8 work/es-419/qa_prep_es.py
python -X utf8 work/es-419/coverage.py
python -X utf8 tools/skill.py qa_gate.py check work/qa/es-419/manifest.tsv work/qa/es-419/verdicts
```

Las hojas de estrés y del inventario ampliado se generan con `sheet.py` a
partir de las capturas crudas de `work/qa/es-419/tow_rm2_es419/`.

## Pendiente para la fase 7

`tools/release.py` sigue apuntando al idioma inglés y exige artefactos que
pertenecen a la fase 7: adaptar la configuración a `es-419`, manifiesto de
historia (`work/qa/es-419/story/manifest.tsv`), `work/qa/es-419/cover` con
`docs/es-419/text_unshown.tsv`, capturas de página en
`docs/es-419/screenshots/`, README y documentos de pulido/errores en español,
y la auditoría del parche firmado. No se empaquetó ni publicó nada.
