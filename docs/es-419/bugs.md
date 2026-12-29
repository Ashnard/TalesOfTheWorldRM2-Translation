# Errores y registro de QA · español latinoamericano

## Verificación de la [versión final 1.0](release-notes-v1.0.md)

- [x] Guía (56c46478). Se corrigió el número de líneas por página y el ajuste del texto. Se comprobaron las 186 entradas (máximo 12 líneas) y se verificaron en PPSSPP Valiosos, mercenarios, artes místicas y los títulos de gestión de misión y grupo.
- [x] Revisión visual (56c46478). Se alcanzaron las 67 escenas y se aprobaron las 133 hojas sin excepciones, incluidas las 27 aperturas de capítulo y las siete categorías del inventario. Se repitieron el capítulo 1 y la navegación del inventario para confirmar las capturas.

- [x] En PPSSPP, la comparación de nivel en `0x191e84` aceptó diferencias de 9 y 10 y rechazó 11 con valores controlados. Se verificó el tutorial corregido en pantalla. No se probó la descarga de mercenarios.
- [x] La Hoja de madera se pudo quitar y equipar sin cuelgue al confirmar a los 60 fotogramas. Se comprobó el depósito con el nuevo mensaje «Hoja de madera al baúl.» y se recuperó el arma.
- [x] La compilación corregida cargó una partida de la RC1. Se probaron combate, inventario, resumen y cambio de piso en la RC1. Las seis películas se decodificaron con el mismo número de fotogramas y audio idéntico al original. Se revisaron muestras de subtítulos, sin partida completa ni escucha humana.

## Historial de las fases 6 y 7

Los registros siguientes corresponden a la compilación interna anterior a la RC1.
Las referencias a la ISO final de esas fases identifican la imagen probada entonces.

### Problemas conocidos (resueltos o asumidos)

- [x] resuelto: la ISO de la fase 6 arranca correctamente y supera
      `tools/check.py`, `batches.py check --lang es-419 --complete` y
      `fit.py check --lang es-419 --complete`.
- [x] resuelto: los recortes de la fase 6 están corregidos y comprobados en la
      ISO final (detalle en `docs/es-419/fase6.md`): etiquetas de interfaz,
      prompts de botón, tácticas, nombres largos de objetos/recetas, prefijo de
      efecto de objeto, placa de zona, título de guía, elección y recaps.
- [x] asumido: cuelgue raro de carga al entrar al bosque con el monstruo
      `bst020`; también ocurre con el disco original bajo emulación y depende
      del tiempo. `jump.py setup` puede reintentarse; no es un cambio de la
      traducción.
- [x] asumido: fallo al saltar desde el menú de capítulos de los
      desarrolladores al capítulo 28 y caminar del vestíbulo a la cubierta:
      limitación de la herramienta de depuración, no de una partida normal.
- [x] asumido: no se probó en hardware PSP real; la compilación se probó solo
      en PPSSPP headless. La fuente de PPSSPP es un sustituto de la del sistema
      PSP y el espaciado en hardware real puede variar ligeramente.
- [x] asumido: el diálogo de guardado del sistema PSP permanece en inglés
      porque pertenece al firmware/emulador, no al parche.
- [x] asumido: las categorías de equipo de la bolsa (Armas, Cuerpo, Cabeza,
      Cara, Manos, Pies, Escudo) estaban vacías en el estado de depuración; sus
      nombres se revisaron en tienda/equipamiento y por ancho estático.
- [x] asumido: la sinopsis solo se recorrió con las entradas disponibles en el
      estado de QA (1–24); no se probaron entradas bloqueadas.
- [x] asumido: no hubo escucha humana del audio ni partida completa de
      principio a fin; se probaron subtítulos, mezcla, gira de 64 escenas, 27
      aperturas de capítulo, prueba sonora, sinopsis, inventario ampliado,
      guardado y revisión de textos.

### Evidencia de QA de la compilación interna

- [x] Gira de 64 escenas y 27 aperturas de capítulo sobre la ISO final
      (`work/qa/es-419/tow_rm2_es419/jump/` y `warp/`); `jump.py regen --texts`
      alcanzó 64/64 escenas.
- [x] QA visual propio: `work/qa/es-419/manifest.tsv` con **130 hojas** en
      `work/qa/es-419/tour/`, todas con veredicto vigente `ok`; 8 hojas
      re-revisadas en la ISO final y `qa_gate.py check` con 0 pendientes,
      0 no-ok y 0 obsoletas; `manifest.tsv.build` ligado a
      `build/tow_rm2_es419.iso` (SHA-1
      `1f6fcb68b7b5298f2392bc498220a75ea671b31a`).
- [x] Recorridos ampliados: prueba sonora (4 hojas), inventario por categorías
      (7 hojas), sinopsis/recap (2 hojas), guardado real con «Save completed»
      (1 hoja) y diálogo largo real (1 hoja).
- [x] Cobertura real: 1 821 de 32 018 ID vistos en pantalla en 67 registros de
      texto; 30 197 restantes declarados como revisados solo en texto en
      `work/qa/es-419/coverage_unseen.tsv` y `docs/es-419/text_unshown.tsv`.
      La lista de dispensas del control `textcover` se generó sobre la gira
      marcadora española, no copiada de la versión inglesa.
- [x] Pase de historia en español: 46/46 capítulos con veredicto `ok` vigente
      en `work/qa/es-419/story/verdicts/` y manifiesto
      `work/qa/es-419/story/manifest.tsv`.
- [x] `tools/smoke.py` sobre la ISO final: exit 0, llega a la primera caja de
      texto.
- [x] `tools/jp_left.py` con `docs/es-419/jp_kept.txt`: 0 cadenas japonesas
      restantes fuera de las 4 etiquetas de depuración D16 declaradas.
- [x] `tools/release.py --lang es-419 --version 1.0`: parche xdelta3 y ZIP
      local generados, parche reaplicado a una copia limpia de la ISO japonesa
      y comparado byte por byte con la compilación probada, auditoría de
      `patchaudit.py` sin datos originales y EBOOT firmado; paquete mantenido
      en local durante la verificación inicial. La [versión final](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/releases/tag/v1.0-es-419)
      se publicó tras la autorización.
