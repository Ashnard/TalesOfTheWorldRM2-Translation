# Tales of the World: Radiant Mythology 2 — español latinoamericano

Parche de traducción al español latinoamericano para **Tales of the World: Radiant Mythology 2** (PSP, `ULJS00175`, versión 1.01). Es un proyecto de fans; no está afiliado a Bandai Namco.

**Versión {VERSION} · Partidas guardadas, misiones y objetos**

La pantalla de guardado y carga vuelve a mostrar las horas y los minutos. Guarda en otra ranura para ver el cambio sin sobrescribir tu partida anterior.

Ajustamos las descripciones, los objetivos y las entregas de las misiones para que se lean los nombres largos y las cantidades. Ahora verás «Encontraste…» al recibir objetos tras un combate y «Obtuviste…» al explorar.

El icono del menú de la PSP muestra «ES {VERSION}». Se conservan los subtítulos de las seis cinemáticas con voz. Si ya usas un parche anterior, aplica el nuevo a la ISO japonesa limpia.

Haz una copia de seguridad de tus partidas antes de jugar. Si ves texto superpuesto, incluye una captura, los pasos y la versión del emulador en tu informe.

## Contenido del paquete

- `TalesOfTheWorldRM2_ES419_v{VERSION}.xdelta`: parche xdelta3.
- `README.md`: esta guía en español.

No se incluye ninguna imagen de disco. Necesitas tu propia copia limpia del juego japonés.

## Requisitos

- Copia limpia de la ISO japonesa original (**ULJS00175**, versión 1.01). Comprueba estos datos antes de parchear:
  - Tamaño: 1 066 598 400 bytes
  - CRC32: `9B3ED950`
  - MD5: `d9d7e0b0c0362a365f08e68163265a77`
  - SHA-1: `02ca9a344c7e76d080bc110aaad9447248bbf220`
  - Valores usados por el parche: {BASE}
- **xdelta3** instalado y disponible en la línea de comandos (probado con xdelta3 3.1.0).
- Un emulador de PSP o una PSP con firmware modificado. La compilación se probó en **PPSSPP** (headless `qa-4`, equivalente a PPSSPP 2.x); no se probó en hardware PSP real.

## Instalación

1. Extrae el ZIP en la carpeta que contiene tu ISO japonesa.
2. Abre una terminal en esa carpeta.
3. Ejecuta el parche creando un archivo nuevo (no modifiques la ISO original):

   ```
   xdelta3 -d -B 1066598400 -s "Tales of the World Radiant Mythology 2 (JPN).iso" TalesOfTheWorldRM2_ES419_v{VERSION}.xdelta tow_rm2_es419.iso
   ```

   Si tu archivo original tiene otro nombre, cámbialo en el comando. Usa siempre un archivo de salida nuevo.
4. Verifica la ISO parcheada antes de jugar:
   - {PATCHED}
5. Copia `tow_rm2_es419.iso` a tu memoria o cárgala en PPSSPP y empieza una partida nueva.

Conserva tu ISO japonesa sin tocar. No apliques el parche sobre una ISO ya parcheada ni encadenes parches. Las partidas guardadas de la versión japonesa pueden no ser compatibles; los estados guardados del emulador dependen de la versión de PPSSPP.

## Qué incluye la traducción

- Los **32 018 identificadores** de texto del juego: historia principal, escenas de conversación (skits), misiones secundarias, concurso (Game Show), diálogos de PNJ y mapas, encargos, menús, objetos, artes, títulos, enemigos, tutoriales, textos de sistema y créditos. Se conservan 7 entradas originales por decisión documentada (4 rótulos internos de la sala de depuración y 3 rellenos).
- Texturas redibujadas en `locales/es-419/gfx/`: cabeceras comunes de menú, ayuda del rompecabezas hexadecimal, tarjeta «Mientras tanto», pancartas de «Victoria Dorada» y el arte de la tarjeta de mercenario.
- Subtítulos en español incrustados en las seis películas con voz (`ev0012`, `ev0013`, `ev0709`, `ev2811`, `ev3002`, `ev3003`), incluida la tarjeta «Un mes después» del epílogo.
- Se conservan el logotipo, los avisos legales y la canción de apertura original, tal como se decidió en el proyecto.
- Nombres, artes y términos siguen las versiones oficiales en inglés de la saga *Tales* cuando existen; se eliminaron los tratamientos honoríficos japoneses y los nombres van en orden occidental.

## Problemas conocidos y limitaciones

- **Solo probado en PPSSPP** (modo headless). No hubo PSP física ni otro emulador; la fuente de PPSSPP es un sustituto de la fuente del sistema PSP, por lo que el espaciado en hardware real podría variar ligeramente.
- Puede aparecer un cuelgue raro de carga al entrar al bosque con el monstruo `bst020`; también ocurre con el disco original bajo emulación y depende del tiempo. La herramienta de depuración reintenta la carga.
- Existe un fallo solo en la herramienta de depuración al saltar desde el menú de capítulos de los desarrolladores al capítulo 28; no afecta a una partida normal.
- El diálogo de guardado del sistema PSP pertenece al firmware/emulador y permanece en inglés.
- La sinopsis solo se recorrió con las entradas disponibles en el estado de QA; no se probaron todas las entradas bloqueadas.
- En la versión 1.0 se probaron 67 escenas y 27 aperturas de capítulo en PPSSPP. En la 1.1.1 verificamos los 165 subtítulos y los 19 719 fotogramas y revisamos muestras de las seis películas. No se hizo una partida completa de principio a fin.
- No hubo escucha humana del audio; se comprobaron los subtítulos incrustados, la mezcla de las pistas y que el audio de las películas es idéntico al original.
- Las categorías de equipo de la bolsa estaban vacías en el estado de depuración; los nombres de equipo se revisaron en tienda/equipamiento y por ancho estático.
- No se probaron funciones en línea ni descargas.
- Esta versión se distribuye como `TalesOfTheWorldRM2_ES419_v{VERSION}.zip`.

## Créditos y aviso

Proyecto de fans sin ánimo de lucro, realizado con asistencia de IA (revisión y control por agentes) y verificado con controles automáticos de texto, ancho, QA visual y revisión independiente. Las herramientas del repositorio son MIT (ver `LICENSE`); el juego, sus textos e imágenes pertenecen a sus respectivos titulares. No está afiliado a Bandai Namco.
