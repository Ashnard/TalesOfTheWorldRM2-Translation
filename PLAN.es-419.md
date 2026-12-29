# Plan de traducción al español latinoamericano

**Objetivo.** Crear un parche xdelta independiente para la ISO japonesa ULJS00175 v1.01.
El jugador solo necesitará su disco original. La rama `es` parte de `802bbfb`.
La rama `main` conserva la versión inglesa 1.0 como referencia.

## 0. Punto de partida comprobado

El catálogo contiene 32 018 identificadores. Hay 32 014 textos en inglés y cuatro entradas
«○○» sin traducción inglesa. Revisar `boot.4294e4`, `boot.4297d8`, `boot.42682c` y
`boot.426c0c` antes de decidir si deben conservarse. El contador de español comienza en cero.

Los archivos `PLAN.md`, `glossary.md`, `docs/status.*` y `docs/decisions.md` documentan el
proyecto inglés. Registrar el avance nuevo en `docs/es-419/status.json`. No reutilizar
aprobaciones, capturas, partidas de depuración ni exenciones de cobertura inglesas.

## 1. Fuente en PPSSPP · completada

El validador original rechazaba los 16 caracteres de «áéíóúüñÁÉÍÓÚÜÑ¿¡». Se comprobó
la solución en diálogo, menú y combate. Ver [resultados](docs/es-419/fuente.md).

1. Verificar el hash del disco con `rom.sha1` y reproducir el control base con
   `python -X utf8 tools/check.py`. Usar directorios locales para herramientas y resultados.
2. Probar «¿Qué pasó? ¡Ánimo, señor!», «Pingüino» y el repertorio completo en diálogo,
   menú y combate. Comparar el ancho calculado y la imagen ampliada tras un arranque en frío.
3. Si falla la ruta nativa, evaluar códigos libres y glifos propios. Compartir el mismo mapa
   entre codificación, decodificación, medición y validación. Comprobar colisiones con los
   controles y símbolos existentes. No eliminar tildes para resolver problemas de espacio.

**Salida.** Ida y vuelta exacta de los 16 caracteres, anchos medidos y capturas legibles sin
recortes. Documentar la solución y sus límites antes de iniciar la traducción por lotes.

## 2. Separar idiomas y automatizar controles · completada

- Usar `--lang es-419` para extracción por lotes, revisión, ajuste, compilación y empaquetado.
  Sin esa opción se conserva la ruta inglesa. Ver [flujo y pruebas](docs/es-419/flujo.md).
- Conservar `jp` y `en` y guardar los párrafos en español por ID en `locales/es-419/`.
  Generar líneas según las cajas reales. Mantener los saltos obligatorios, incluido el salto
  final de las sinopsis, y el límite de 128 líneas. Proteger nombres, variables y códigos.
- Mostrar japonés, inglés y español juntos al revisar. Adaptar `tools/batches.py` para
  distinguir pendientes, aprobados y textos conservados con motivo. Rechazar IDs duplicados,
  ausentes o desactualizados, caracteres sin glifo y cualquier sustitución silenciosa por inglés.
- Separar cachés, películas, estados y manifiestos por idioma. Reservar
  `build/tow_rm2_es419.iso` y `work/qa/es-419/`. Probar que la ruta inglesa sigue intacta.

**Salida.** Una compilación de prueba acepta una muestra española y el control de publicación
rechaza la misma muestra incompleta. El archivo japonés original permanece intacto.

## 3. Piloto de 120 entradas · aprobado

El [piloto](docs/es-419/piloto/revision.html) y sus [resultados de prueba](docs/es-419/piloto/README.md)
recibieron la aprobación del usuario. La publicación de la versión 1.0 se autorizó por separado.

Seleccionar 40 diálogos de historia, 20 conversaciones opcionales, 20 etiquetas de menú,
15 textos de combate, 15 misiones y 10 textos de tutorial o sinopsis. Incluir variables,
humor y cajas estrechas. Añadir una textura y un fragmento de película como pruebas aparte.
Adaptar las reglas de voz de `glossary.md` y `docs/translator-brief.md` con la
[propuesta de estilo](docs/es-419/estilo.md). Revisar el español contra el japonés y en pantalla.

**Salida.** Entregar ejemplos comparados, capturas y términos dudosos para aprobación del
usuario antes de traducir en serie. Registrar decisiones y motivos en `docs/es-419/`.

## 4. Traducción y revisión · completada

Ver [avance y pendientes](docs/es-419/fase4.md).

Trabajar primero menús, nombres y términos frecuentes, después historia en orden narrativo,
conversaciones, misiones, tutoriales, objetos, enemigos, sistema y créditos. Separar traducción
y revisión. Comprobar contexto, voz, concordancia, límites en bytes y ancho tras cada lote.
Revisar los 46 conjuntos narrativos y volver a revisar cada corrección importante.

**Salida.** Los 32 018 IDs tienen traducción revisada o una excepción individual justificada.
No quedan incidencias críticas ni importantes.

## 5. Gráficos y subtítulos · completada

Inventariar las imágenes con texto desde `docs/re/graphics.md`. Redibujar los rótulos en
español, revisar licencias de fuentes y validar los acentos. Adaptar las seis películas
habladas desde las fuentes originales y sus tiempos. Revisar sincronización, cortes de línea,
legibilidad y audio. Proponer conservar logotipos, avisos legales y canción inicial.

## 6. QA en emulador

Repetir el recorrido de 64 escenas y las 27 aperturas de capítulo con la nueva ISO.
Crear un manifiesto propio para cada captura y ampliar el recorrido donde falte contexto.
Comprobar inventario, tienda, arena, tácticas, nombres largos, variables, guardado y sinopsis.
Revisar los textos en su caja real siempre que sea posible. Distinguir los vistos en pantalla
de los revisados solo como texto. La gira inglesa registró 689 IDs y dejó 31 329 con exención.
Investigar esa brecha y registrar la cobertura real del español.

**Salida.** Arranque correcto, controles estáticos limpios, cero capturas pendientes u obsoletas,
errores corregidos y comprobados, y lista explícita de pantallas o plataformas sin probar.

## 7. Publicación de la versión 1.0

El [paquete final](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/releases/tag/v1.0-es-419) se publicó como
`TalesOfTheWorldRM2_ES419_v1.0.zip`. Incluye el parche y la guía en español.
Tras la auditoría, se aplicó el parche a una ISO japonesa limpia y se verificó que el
resultado coincidía byte por byte con la compilación probada.
Consulta las [sumas de comprobación y limitaciones](docs/es-419/release-notes-v1.0.md).
La [RC1](docs/es-419/release-notes-v1.0-rc.1.md) se conserva como referencia histórica.
