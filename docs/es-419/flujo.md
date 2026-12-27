# Fase 2 · Flujo de traducción

El idioma predeterminado de las herramientas sigue siendo el inglés. Para trabajar en
español, ejecutar los comandos desde la raíz de la rama `es-419`. Los campos `jp` y `en`
de `script/` son referencias. La edición se hace en `locales/es-419/text/*.json`.

## Preparar e importar un lote

```powershell
python -X utf8 tools/batches.py split --lang es-419 --size 120 --out work/es-419/ronda01
python -X utf8 tools/batches.py merge --lang es-419 work/es-419/ronda01/b000.json
python -X utf8 tools/batches.py check --lang es-419
python -X utf8 tools/fit.py check --lang es-419
```

Entre `split` y `merge`, editar solo las entradas elegidas. Conservar el ID, la huella
`source`, los campos de referencia y la caja. Cambiar `state` a `draft` y escribir
`paragraphs` como una lista de cadenas. Cada elemento empieza en una línea nueva.
El programa calcula las demás líneas según la caja. El archivo importado toma el nombre
del lote. Usar nombres únicos en rondas posteriores. Una segunda importación no reemplaza
el trabajo anterior. Después de importar, editar el archivo de `locales/es-419/text/`.

El inventario está vinculado a los 32 018 ID de la versión inglesa 1.0. Si cambia una
referencia, revisar su traducción y actualizar la huella antes de volver a aprobarla.
Los nombres compuestos del glosario y las expresiones de `locales/es-419/terms.json`
se mantienen juntos al ajustar líneas. Ampliar esa lista durante el piloto.

## Revisar

```powershell
python -X utf8 tools/batches.py pairs --lang es-419
python -X utf8 tools/batches.py chapters --lang es-419
python -X utf8 tools/batches.py check --lang es-419 --complete
```

El primer comando genera `work/es-419/review.jsonl` con japonés, inglés, español ajustado,
caja, estado y huella de revisión. El segundo organiza 46 capítulos en
`work/qa/es-419/story/chapters/`. El último debe fallar mientras queden pendientes.

| Estado | Tratamiento |
|---|---|
| `pending` | ID sin traducir. También se asigna si no hay registro local. |
| `draft` | Borrador disponible para revisión y pruebas. |
| `approved` | Tras revisar, copiar el valor `review` de la exportación al registro y cambiar su estado. |
| `retain` | Propuesta de conservar el original japonés. Usar `paragraphs: []` y explicar el motivo en `reason`. |
| `kept` | Excepción revisada. Copiar `review` como en una aprobación. |

La huella detecta cambios en el texto, los saltos generados, la fuente o el motivo.
Para revisar una corrección, volver a `draft` o `retain` y generar otra exportación.
El control automático no sustituye la revisión humana del contenido.

## Previsualizar en PPSSPP

```powershell
python -X utf8 tools/build.py --lang es-419 --preview
python -X utf8 tools/smoke.py build/preview_es419.iso
python -X utf8 tools/debug/jump.py setup --lang es-419 --rom build/preview_es419.iso
python -X utf8 tools/debug/jump.py go menu_main battle --lang es-419 --rom build/preview_es419.iso --texts
```

La vista previa conserva los textos pendientes y los recursos gráficos y audiovisuales
del disco japonés. Las capturas y los estados se separan por nombre de ISO bajo
`work/qa/es-419/` y `work/states/es-419/`. Repetir `setup` después de cada compilación.

![Dos textos de prueba en el menú](fase2-menu.png)
![Texto de prueba en combate](fase2-combate.png)

## Controles de entrega

La compilación sin `--preview` exige que cada ID esté aprobado o conservado con motivo.
Usa `locales/es-419/gfx/`, sus subtítulos en `movie_subs/` y la caché
`work/es-419/movie/`. Su salida es `build/tow_rm2_es419.iso`. La opción `--marker`
genera `build/marker_es419.iso`. La entrega necesitará sus propios manifiestos de QA,
capturas, informe de cobertura y guía `locales/es-419/README.md`.

En la fase 2 se comprobaron tres borradores de `probe.json` y quedaron 32 015 ID
pendientes. El comando `python -X utf8 tools/release.py --lang es-419 --version 1.0`
rechazó la muestra antes del empaquetado. La ruta de publicación completa se probará
cuando estén disponibles el texto, los recursos y los resultados de QA en español.

| Imagen comprobada | SHA-1 |
|---|---|
| Vista previa de los tres borradores | `c32028b199864fd69bc5cee5a92146119ec4a21a` |
| Reconstrucción inglesa con los seis vídeos de la versión 1.0 | `fa4032ebee6154f20a1fca90f50c7ed418fc5846` |

El piloto de 120 entradas se seleccionará por categoría según el plan. Los lotes
automáticos se ordenan por archivo y no constituyen por sí solos el piloto.
