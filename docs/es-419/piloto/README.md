# Piloto de español latinoamericano

[Abrir la revisión](revision.html). Las notas se pueden descargar antes de cerrar la página.
Para dar una indicación puntual basta con mencionar el ID. Ninguna entrada se ha aprobado aún.

| Muestra | Entradas | Prueba |
|---|---:|---|
| Historia | 40 | Seis escenas iniciales. Se leyeron 37 líneas en pantalla. |
| Charla | 20 | Conversación completa de Mao, Suzu, Philia y Eugene. |
| Menús | 20 | Menú principal, Biblioteca y Sistema. |
| Combate | 15 | Ayuda durante la batalla y pantalla de resultados. |
| Misiones | 15 | Títulos, clientes, lugares y cuatro descripciones. El tablero probado ofreció otras misiones. |
| Guía | 10 | Índice y página de controles. |

El archivo `locales/es-419/text/pilot.json` añade 117 borradores. Los otros tres están en
`probe.json`. Las tres variantes de historia que no aparecieron en esta ruta son
`ev0001.003`, `ev0008.005` y `ev0008.006`. El texto japonés de los nombres en pantalla
queda fuera de la muestra. La prueba visual de la interfaz fue parcial. Las 120 entradas
pasaron los controles de caracteres, variables y espacio.

La primera compilación no pudo reubicar el título de resultados. «Balance» cabe en los
ocho bytes disponibles con el terminador. En la guía se perdían letras al final de dos
líneas. Se redujo el máximo español de 335 a 300 unidades y se verificó la página completa.
Se equilibraron las líneas de diálogo sin aumentar el número de renglones.

La ISO `build/preview_es419.iso` pasó el arranque en frío, nueve recorridos de PPSSPP
y la comparación de sectores. SHA-1 `191b1e96e2e97f04b519994ab136e68bbfdfd08a`.
La textura de transición se codificó en PPT y se volvió a leer. El fragmento de 19,56 s
usa cuatro subtítulos de `ev0012` y se generó sin audio para evaluar la lectura.
Ambas pruebas son independientes de la ISO. El video queda en `work/es-419/pilot/`.

## Reproducir

Tras los pasos de compilación y preparación de estados del [flujo](../flujo.md),
ejecutar desde la raíz del proyecto los siguientes comandos.

```powershell
python -X utf8 tools/debug/pilot_es.py
python -X utf8 tools/pilot_media.py
python -X utf8 tools/pilot_review.py
python -X utf8 tools/test_pilot_page.py
```

El último comando requiere Edge. Las capturas seleccionadas corresponden al piloto original.
Si se cambia el texto, renovar también las capturas afectadas antes de solicitar otra revisión.
