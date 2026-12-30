# Español latinoamericano 1.1.1 · Subtítulos e icono del menú XMB

**Descarga actualizada.** El icono del menú de la PSP ahora muestra **ES 1.1.1**. Es el único cambio frente a la primera descarga de la versión 1.1.1. Si ya la tienes, actualizar es opcional.

Ajustamos los subtítulos de las seis cinemáticas con voz para que sigan el ritmo del diálogo japonés. Dividimos frases largas y acortamos algunas réplicas para respetar las pausas, en especial en el relato del Árbol del Mundo, el desenlace y el epílogo.

Esta versión conserva la corrección de reproducción en PSP de la versión 1.1. La apertura, el audio original y todos los datos fuera de esas seis películas y del icono del menú XMB permanecen intactos.

## Instalación

Haz una copia de seguridad de tus partidas. Extrae **TalesOfTheWorldRM2_ES419_v1.1.1.zip** y aplica el parche xdelta3 a la ISO japonesa limpia (ULJS00175, versión 1.01), aunque ya uses una versión anterior. [Guía de instalación](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/blob/v1.1.1-es-419/README.md#parche).

## Verificación

Revisamos una captura de cada uno de los 165 subtítulos. Todos caben en dos líneas como máximo y ninguno supera los 18 caracteres por segundo. Se decodificaron los 19 719 fotogramas y se comprobó que el audio coincide con el original.

En una prueba temporal en PPSSPP, la escena de los barcos sustituyó a la apertura y llegó al último subtítulo antes de volver al título. Conservamos las revisiones anteriores de las demás escenas tras comparar la imagen con la versión 1.1 byte por byte. Queda pendiente probar esta versión en una PSP física.

- ISO japonesa · SHA-1 `02ca9a344c7e76d080bc110aaad9447248bbf220`
- ISO en español · 1 076 158 464 bytes · CRC32 `F8F821C6` · SHA-1 `735426d6f3fe4cc8246ffd6cc4aea56f5a9a9ab2`

Al aplicar el parche a la ISO original se obtuvo una copia idéntica a la compilación probada.

| Archivo | Bytes | SHA-1 | SHA-256 |
|---|---:|---|---|
| `TalesOfTheWorldRM2_ES419_v1.1.1.zip` | 42455234 | `2956ce4b117443d236d71d262c349eedd1fec52f` | `ffcc1248c4eb35f3d72de44f6fb813ab6e5b583d1a9263beac2374b1f4ffc96c` |
| `TalesOfTheWorldRM2_ES419_v1.1.1.xdelta` | 42449107 | `4e26b354d133f5f9eb539fd659b021d372c2434a` | `cff9e50c32e08d591f8f0d7d15243e5caeb7e5ac2a0a81bf8839a27065a080ff` |
