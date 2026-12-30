# Español latinoamericano 1.1.1 · Sincronización de los subtítulos

Ajustamos los subtítulos de las seis cinemáticas con voz para que sigan el ritmo del diálogo japonés. Dividimos frases largas y acortamos algunas réplicas para respetar las pausas, en especial en el relato del Árbol del Mundo, el desenlace y el epílogo.

Esta versión conserva la corrección de reproducción en PSP de la versión 1.1. La apertura, el audio original y todos los datos fuera de esas seis películas permanecen intactos.

## Instalación

Haz una copia de seguridad de tus partidas. Extrae **TalesOfTheWorldRM2_ES419_v1.1.1.zip** y aplica el parche xdelta3 a la ISO japonesa limpia (ULJS00175, versión 1.01), aunque ya uses una versión anterior. [Guía de instalación](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/blob/v1.1.1-es-419/README.md#parche).

## Verificación

Revisamos una captura de cada uno de los 165 subtítulos. Todos caben en dos líneas como máximo y ninguno supera los 18 caracteres por segundo. Se decodificaron los 19 719 fotogramas y se comprobó que el audio coincide con el original.

En una prueba temporal en PPSSPP, la escena de los barcos sustituyó a la apertura y llegó al último subtítulo antes de volver al título. Conservamos las revisiones anteriores de las demás escenas tras comparar la imagen con la versión 1.1 byte por byte. Queda pendiente probar esta versión en una PSP física.

- ISO japonesa · SHA-1 `02ca9a344c7e76d080bc110aaad9447248bbf220`
- ISO en español · 1 076 158 464 bytes · CRC32 `D8542CFF` · SHA-1 `19319d0496384659fd4e0ddde5fc04491cc92b02`

Al aplicar el parche a la ISO original se obtuvo una copia idéntica a la compilación probada.

| Archivo | Bytes | SHA-1 | SHA-256 |
|---|---:|---|---|
| `TalesOfTheWorldRM2_ES419_v1.1.1.zip` | 42429224 | `f00ec967d633900702e6b9a2378cd75bbbb40760` | `eb5059c253b1ad295733c039a0af167661f82976ef5b8edb2557e5de77b7faac` |
| `TalesOfTheWorldRM2_ES419_v1.1.1.xdelta` | 42423255 | `f8d8b108e9709774caf3b0cfb346065b47238e7a` | `4f3fdead1eedb07dac4b408144abeb293ef5c1ff9c65cef57131b77861b52a52` |
