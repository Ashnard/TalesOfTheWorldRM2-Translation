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

Estado final verificado con
`python -X utf8 tools/batches.py --lang es-419 check --complete` (salida 0):
32 018 IDs, 32 011 `approved`, 7 `kept`, 0 `draft`, 0 `pending`.
Los 7 `kept` son las 4 etiquetas de depuración `mapShip_f3.001`–`004`
(decisión D16) y los 3 espacios de relleno de `blank01`. Las 4 entradas `○○`
se conservan como `○○` en `t019` (2) y `t002`/`t003` (2), ya aprobadas.
Herramientas de control en `work/es-419/fase4/` (`make_batches.py`,
`apply_map.py`, `merge_done.py`, `packet.py`, `check_verdict.py`,
`approve.py`, `apply_ready.py`).

- Se tradujeron y revisaron los 190 lotes `t000`–`t189` (ventanas, diálogo,
  objetos, artes, arena, guías, resúmenes, recuerdos, etiquetas y música).
  Se revisaron y aprobaron además los borradores heredados de `efectos01`,
  `misiones01`, `quests001`–`quests015`, `skits007`–`skits009` y `story008`.
- Consistencia: se unificó «mitrilo» (incluidos 11 nombres de `t027` y la
  descripción de `t043`), «Meka/meka» en `t115`–`t116` (tarea `meka_fix`) y
  se normalizaron términos de enemigos, clases, objetos y lugares contra los
  archivos aprobados.
- Sin empaquetado ni publicación: la fase 4 queda cerrada; la publicación
  requiere autorización aparte.
