# Tales of the World: Radiant Mythology 2 — Español latinoamericano 1.1.3

[Descargar el ZIP](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/releases/download/v1.1.3-es-419/TalesOfTheWorldRM2_ES419_v1.1.3.zip) · `v1.1.3-es-419`

## Cambios desde la versión 1.1.2

- La pantalla de guardado y carga de la PSP muestra las horas y los minutos, incluso en partidas de más de 100 horas. Ajustamos el espaciado de los nombres y las estadísticas del grupo.
- Corregimos 11 textos de misiones. Los nombres largos de objetos y enemigos ya no desplazan las cantidades fuera del recuadro. También ajustamos las ubicaciones, los pisos y los diálogos de entrega.
- Ahora aparece «Encontraste [objeto]» por cada objeto recibido tras un combate y «Obtuviste [objeto]» al explorar. Si falta el nombre, aparece «Obtuviste un objeto». Se conserva el aviso de inventario lleno.
- El icono del menú de la PSP indica **ES 1.1.3**.

## Instalación

Respalda tus partidas. Para ver el tiempo corregido, guarda en una ranura nueva. Las descripciones de las partidas anteriores se actualizan al volver a guardar.

Extrae el ZIP y aplica el parche con xdelta3 a tu ISO japonesa limpia (ULJS00175, v1.01). No encadenes parches. El ZIP solo contiene el parche y la guía.

```sh
xdelta3 -d -B 1066598400 -s "Tales of the World Radiant Mythology 2 (JPN).iso" TalesOfTheWorldRM2_ES419_v1.1.3.xdelta tow_rm2_es419.iso
```

## Pruebas

En PPSSPP comprobamos el tiempo de juego de 0:04 a 789:56, los datos del grupo, seis casos de misiones y dos objetivos con nombres largos. También probamos objetos consecutivos, nombres largos, el inventario lleno y el mensaje sin nombre. De los 10 816 archivos de la ISO, solo cambió el icono respecto a la compilación probada. Conservamos la revisión visual anterior para las pantallas sin cambios. No se hizo una partida completa ni se probó en una PSP física.

## Verificación

| Archivo | Bytes | SHA-1 | SHA-256 |
|---|---:|---|---|
| `TalesOfTheWorldRM2_ES419_v1.1.3.zip` | `42455419` | `87806891386dc586b736e326d66ab59ce1e95974` | `2d8c550d43b11ade7916ac7bfd5c000015e260302378c30f04bea240bad0e66e` |
| `TalesOfTheWorldRM2_ES419_v1.1.3.xdelta` | `42449171` | `e18be3be0170e84b44369f30db6c2c6552d4064d` | `1e9c084ea64fba73b4c9c0e13d64c6a76a2db47b9698b4c31f959e1ebd6fc164` |

| ISO | Bytes | CRC32 | SHA-1 |
|---|---:|---|---|
| Japonesa | 1066598400 | `9B3ED950` | `02ca9a344c7e76d080bc110aaad9447248bbf220` |
| Parcheada | 1076158464 | `AD880C6F` | `e20e933fcdaf0231f924be72a65ee1cfa2579e25` |
