# Radiant Mythology 2 · Español latinoamericano 1.1.2

Actualizamos 24 textos. La guía de combate y el tutorial ahora llaman «Combo infinito» al mismo ataque en cadena. Los diálogos de la familia Aileron usan «Despertar de muertos», como en la lista de artes.

También corregimos «Flor del eco», «Dama Mariposa», las pistas del concurso y varias etiquetas de menú. En espacios reducidos usamos «Ran.» para «Ranura». Conservamos los nombres propios y las expresiones en inglés que Janis usa en el diálogo original.

## Instalación

Haz una copia de seguridad de tus partidas. Extrae `TalesOfTheWorldRM2_ES419_v1.1.2.zip` y sigue la guía incluida. Aplica el parche a la ISO japonesa limpia de ULJS00175, versión 1.01, incluso si ya usas una traducción anterior. El icono de la PSP mostrará **ES 1.1.2**.

```powershell
xdelta3 -d -B 1066598400 -s "Tales of the World Radiant Mythology 2 (JPN).iso" TalesOfTheWorldRM2_ES419_v1.1.2.xdelta tow_rm2_es419.iso
```

## Verificación

En PPSSPP Headless comprobamos seis escenas y la página «Combo infinito». Verificamos las etiquetas de menú en memoria y los tres registros de «Dama Mariposa» en el archivo de misiones de la ISO. No vimos esas tres misiones en pantalla.

De los 10 816 archivos de la compilación probada, solo cambió el icono del menú XMB para la versión final. Comprobamos el arranque de esta versión y reutilizamos la revisión visual anterior para las pantallas sin cambios. No se hizo una partida completa ni se probó en una PSP física.

- ISO japonesa · 1 066 598 400 bytes · CRC32 `9B3ED950` · SHA-1 `02ca9a344c7e76d080bc110aaad9447248bbf220`
- ISO en español · 1 076 158 464 bytes · CRC32 `F00E3AA4` · SHA-1 `742e3a0458f5fb80dff9d170a90613b58d89e8b4`

Aplicamos el parche a una copia limpia y obtuvimos una ISO idéntica a la versión final. El ZIP contiene el parche y la guía de instalación.

| Archivo | Bytes | SHA-1 | SHA-256 |
|---|---:|---|---|
| `TalesOfTheWorldRM2_ES419_v1.1.2.zip` | 42455013 | `dd2c38e87859193ff336b6f96ac200a2656482ea` | `6be8d1431a6d7ee5e614df9b2db1f98d56b0c8495472fe5313873f4c34aede82` |
| `TalesOfTheWorldRM2_ES419_v1.1.2.xdelta` | 42448924 | `c51e9f367881c3d842c992b674a00a3b707d4f01` | `1776bf058a2fd5fcb8c9e35b044db31c241fcd8bcf6bcab225166830b5798cd2` |
