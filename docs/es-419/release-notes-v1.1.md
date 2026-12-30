# Español latinoamericano 1.1 · Corrección de las cinemáticas en PSP

La versión 1.1 corrige un problema que hacía que las cinemáticas con subtítulos se saltaran o terminaran antes de tiempo en PSP. Volvimos a codificar las seis películas con voz, reconstruimos sus índices de fotogramas y mejoramos la redacción de varios subtítulos.

## Instalación

Haz una copia de seguridad de tus partidas. Extrae **TalesOfTheWorldRM2_ES419_v1.1.zip** y aplica el parche xdelta3 a la ISO japonesa original (ULJS00175, versión 1.01), aunque ya uses el parche 1.0. [Guía de instalación](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/blob/v1.1-es-419/README.md#parche).

## Verificación

Revisamos los 153 subtítulos y comprobamos que los 19 719 fotogramas se decodifican y que el audio es idéntico al original. Conservamos la revisión visual de la versión 1.0 tras comprobar que fuera de esas seis películas ambas imágenes son idénticas byte por byte.

La corrección se probó en una PSP con la escena de los barcos de la versión inglesa. La versión en español aún necesita confirmación en una PSP real.

- ISO japonesa · SHA-1 `02ca9a344c7e76d080bc110aaad9447248bbf220`
- ISO en español · 1 076 158 464 bytes · CRC32 `47E705A9` · SHA-1 `3ecef518050d21176e6c5a0264833add0dcca51b`

El parche aplicado a la ISO japonesa reprodujo la compilación probada byte por byte. En PPSSPP, la escena de los barcos se reprodujo hasta el último subtítulo en una prueba temporal que la colocó al inicio del juego. El parche conserva la apertura original.

| Archivo | Bytes | SHA-1 | SHA-256 |
|---|---:|---|---|
| `TalesOfTheWorldRM2_ES419_v1.1.zip` | 42458178 | `3f5ab7e10d560fde1176ecf8b1c278bc562d7144` | `5f4c44604b11f4e147bc76a578066c31af1128707fe46ee9207bead8382ab9cc` |
| `TalesOfTheWorldRM2_ES419_v1.1.xdelta` | 42452222 | `ab15e46b7386b313efe56b10a06d7322fcde4dd8` | `b0c921409fe4a1921e57952850227f92e0bc5069bf2e36772eb289511250a07c` |
