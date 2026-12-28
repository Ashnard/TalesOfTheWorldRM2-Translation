# Pulido · español latinoamericano

Registro de ajustes de estilo y de revisión de la fase 6. Todo lo listado queda
cerrado y comprobado en la ISO final (`build/tow_rm2_es419.iso`, SHA-1
`1f6fcb68b7b5298f2392bc498220a75ea671b31a`).

## Ajustes de texto y de interfaz (fase 6)

- [x] Etiquetas de interfaz recortadas ajustadas al ancho real medido en captura:
      `Puntos grado` (barra lateral), `Grado mínimo` (cambio de clase),
      `Info objetivo`, `Reglas`, `Marcas`, `Ley`, `Máx` (arena),
      `Rango`, `Blanco`, `Aliado`, `Probadas`, `Repetir misión`, `Datos`
      (tablero/contador de encargos).
- [x] Prompts de botón ajustados a su posición fija: `Página`, `OK`, `Salir`
      (arena y batallas), `Atrás` (menús de 256×24), `Elegir`, `Cantidad`,
      `Tirar`, `Cambiar`, `Usar arte`, `Fijar`.
- [x] Opciones de ritmo de texto: `Al instante` → `Ahora` para que quepa en su
      columna sin solapar `Rápido`.
- [x] Nombres de táctica: `Pelea libre`, `Al máximo`, `Cercano`; diálogo de la
      quête lateral `sq009_02_007` actualizado para citarlos.
- [x] Nombres largos de objetos/recetas (111 entradas `item_name`/`arte_name`,
      64 nombres únicos con sus duplicados de lectura) ajustados a ≤194
      unidades para las listas de dos columnas de la bolsa: platos, materiales,
      accesorios, conjuntos de equipo, objetos clave de música, consumibles y
      materiales de monstruo. Títulos de misión y guía que citaban esos objetos
      actualizados.
- [x] Prefijo de efecto de objeto `Para todo el grupo: ` → `Grupo entero: `
      (14 caracteres con espacio final) para que no se trunque en el búfer de
      14 bytes del juego.
- [x] `Guía de mercenarios` → `Mercenarios` para separar la flecha de submenú;
      placa de zona `Cubierta` → `Piso`, coherente con el mapa del barco.
- [x] Elección `¿Era el encargo de los animales, no?` → `¿Era el encargo de los
      animales?` para que no se recorte el signo de cierre.
- [x] Recaps de la sinopsis envueltos a ≤25 caracteres por línea para evitar
      huecos dentro de palabras; 5 recaps largos condensados sin perder hechos
      (`ep38`, `ep52`, `ep53`, `ep59`, `ep70`) y los 71 recaps re-aprobados.
- [x] Revisión de terminología y nombres del piloto/fase 4 mantenida:
      `Meka`, `mitrilo`, `embajador` y `○○` conservados donde corresponden.
- [x] No quedan notas menores sin resolver de la revisión visual de fase 6;
      las 130 hojas del manifiesto tienen veredicto `ok` vigente.

## Criterios editoriales aplicados

- [x] Español latinoamericano neutro; sin voseo ni localismos marcados.
- [x] Se evitaron abreviaturas forzadas; cuando una etiqueta no cabía se buscó
      una palabra corta natural (`Salir`, `Ahora`, `Página`, `Tirar`, etc.) o
      se ajustó la traducción del objeto.
- [x] Nombres y términos de *Tales* siguen las versiones oficiales en inglés
      cuando existen; orden occidental y sin honoríficos.
- [x] Se conservan los códigos y variables (`%s`, `%d`, `$X`, `○○`) y los
      saltos de página del juego; los controles estáticos lo verifican.
- [x] Los textos aprobados se mantienen en `locales/es-419/text/` con hashes
      de revisión válidos; los cambios de fase 6 se registraron con el flujo
      `fix6_*` (`work/es-419/fase4/`).

## Dispensas y falsos positivos documentados

- [x] `章` del menú de capítulos de la sala de depuración: original japonés
      conservado (decisión D16); el único japonés que queda en la ISO
      (`mapShip_f3.001–004`), declarado en `docs/es-419/jp_kept.txt`.
- [x] Fragmento `…mester` detrás de la ventana «Información» en
      `full/class_change`: resto de la escena de fondo de la sala de
      depuración, idéntico en la versión inglesa original.
- [x] `???` de dificultad y pistas de música en inglés de la prueba sonora:
      cadenas originales del juego.
- [x] Diálogo de guardado de la firmware de PSP (`Save`, `NEW DATA`,
      `Back`, `Enter`): no pertenece al parche.
- [x] Logotipos, avisos legales y canción de apertura: conservados como en el
      original (decisiones del proyecto).
- [x] Textos que se están escribiendo en pantalla (`La misión fue un éx`,
      `No puedes cambiar d`): animación normal, no recortes.
