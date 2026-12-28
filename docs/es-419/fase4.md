# Fase 4 · Primera ronda

Se aprobaron las 120 entradas del piloto y se registraron sus huellas de revisión.
La primera ronda añadió 468 borradores. Quedan 31 430 entradas pendientes.

| Archivo | Entradas | Alcance |
|---|---:|---|
| historia01 | 100 | Hasta ev0010.013. Kanonno aclara que la tripulación también pide ayuda al gremio. |
| charlas01 | 100 | Hasta cv02_08.004. Kyle se interrumpe en «¡Pa...!» para no adelantar la revelación. |
| misiones01 | 120 | Hasta quest.0888. Revisar los nombres de clientes y lugares. |
| nombres01 | 143 | Nombres, clases y títulos. Contrastar las etiquetas compactas con la pantalla. |
| enemigos01 | 5 | Nombres vinculados a las primeras misiones de caza. |

Los agentes de historia y charlas intercambiaron sus lotes para la primera revisión.
Se aplicaron las dos correcciones señaladas. Todos los borradores siguen pendientes de
aprobación. Revisar «Descender», «Árbol del Mundo», «Nido Negativo» y «Guardia templario»
antes de fijarlos en el glosario.

La vista previa contiene 588 entradas en 27 archivos. Pasó los controles de texto,
arranque en frío y comparación de sectores. La prueba de arranque no cubre las escenas
nuevas. Regenerar los estados de PPSSPP antes de recorrerlas.

## Etiquetas pendientes por ancho

Estas propuestas superan el espacio actual. Revisar el campo antes de abreviar.

| ID | Propuesta |
|---|---|
| boot.41d4c0 | Aspirante a héroe |
| boot.41d4f0 | As de la espada |
| boot.41d528 | Arco y espada |
| boot.41d66c | Nueva Elegida |
| boot.41d700 | Gran espíritu |
| boot.41d758 | Maestra de círculos |
| boot.41d798 | Hijo del duque |
| boot.41d818 | Espadachín misterioso |
| boot.41d85c | Hijo de mercader |
| boot.41d87c | Hija del alcalde |
| boot.41d8ac | Chica de cuento |

## Avance de la fase 4 (lote por lotes `t000`–`t189`)

Estado verificado con `python -X utf8 tools/batches.py --lang es-419 check`:
32 018 IDs, 15 457 `approved`, 7 `kept`, 4 109 `draft`, 12 445 `pending`.
Los 7 `kept` son las 4 etiquetas de depuración `mapShip_f3.001`–`004`
(decisión D16) y los 3 espacios de relleno de `blank01`. Las 4 entradas `○○`
se conservan como `○○`: dos ya están aprobadas en `t019` y dos siguen en
borrador dentro de `t002`/`t003`. Herramientas de control en `work/es-419/fase4/`
(`make_batches.py`, `apply_map.py`, `merge_done.py`, `packet.py`,
`check_verdict.py`, `approve.py`, `apply_ready.py`).

- Traducción pendiente: 918 entradas de `window` (`t102`, `t103`, `t106`–`t109`),
  11 470 de `dialogue` (`t110`–`t186`, `t189` del bloque `misc_ui`) y 57 de
  etiquetas `field_*` dentro de `t189`.
- Revisión pendiente (4 109 `draft`): `quests002`–`quests014` (1 528),
  `t002`/`t003` (600), `t008` (11), `t016`/`t017` (170) y los lotes
  `t094`–`t101`, `t104`/`t105` (1 800). El resto de los lotes `t000`–`t093`
  ya está aprobado.
- Nota de consistencia: `t030`/`t031`/`t032`/`t044`–`t048` unificaron
  «mitrilo»; conviene repasar `t027` ya aprobado si se quiere la misma grafía.
- Sin empaquetado ni publicación: la fase 4 sigue en curso y la publicación
  requiere autorización aparte.
