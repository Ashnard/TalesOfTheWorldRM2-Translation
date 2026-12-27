# Fase 1 · Fuente y codificación

Se verificaron los 16 caracteres en PPSSPP con arranque en frío y estados nuevos.
La ISO de prueba conserva el guion inglés salvo los rótulos de diagnóstico y usa las
películas originales. No es una traducción jugable en español.

![Diálogo con signos de apertura, eñe y diéresis](dialogo.png)
![Menú con las 16 letras y signos](menu.png)
![Menú de combate](combate.png)

## Resultados

La serie «áéíóúüñÁÉÍÓÚÜÑ¿¡» ocupa 32 bytes y 207 unidades. A tamaños 12, 13 y 14
corresponde a 124,2, 134,55 y 144,9 píxeles de avance. La tinta visible en las
capturas abarca aproximadamente 123, 133 y 143 píxeles. Se revisaron los recortes
ampliados y las tres líneas de diálogo. No se probó una PSP física.

| Caracteres | Avances en unidades de 1/20 |
|---|---|
| á é í ó ú ü ñ | 13 13 8 13 13 13 13 |
| Á É Í Ó Ú Ü Ñ | 16 14 8 16 15 15 15 |
| ¿ ¡ | 15 7 |

## Implementación

El texto fuente está en Unicode. La conversión nativa de Python necesita tres bytes EUC-JP
por carácter español. `tools/spanish.py` normaliza a NFC y asigna A7A1–A7B0 a la serie
anterior, en ese orden. La tabla de conversión del juego en 0x49CE78 apunta así a los
glifos latinos de libfont. La tabla de anchuras en 0x4A8B4C sigue ordenada y conserva
473 entradas. Las 16 letras cirílicas y los 16 símbolos matemáticos reservados por esta
implementación no aparecen en el catálogo japonés ni en el inglés. Las pruebas comprueban
esa condición y el codificador rechaza los caracteres reservados.

En la primera prueba las mayúsculas acentuadas empezaban hasta 2,03 píxeles por encima de
la textura. Desplazar todas las letras recortaba los descendentes. El ajuste en 0x25C6C0
limita la coordenada vertical a cero cuando resulta negativa. Reutiliza un epílogo duplicado
del mismo procedimiento. Los demás glifos mantienen su posición. Se firma el ejecutable.

## Reproducción desde la raíz del proyecto

Crear `work/` si aún no existe. Usar la ISO japonesa de `rom.sha1`.

```powershell
python -X utf8 tools/check.py
python -X utf8 tools/build.py --font-probe
python -X utf8 tools/smoke.py build/font_es419.iso
python -X utf8 tools/debug/jump.py setup --rom build/font_es419.iso
python -X utf8 tools/debug/jump.py go menu_main battle --texts --rom build/font_es419.iso
python -X utf8 tools/debug/jump.py view '¿Qué pasó? ¡Ánimo, señor!\nPingüino\náéíóúüñÁÉÍÓÚÜÑ¿¡' --rom build/font_es419.iso
```

ISO de prueba SHA-1 `664a46b32f4d9b3e6d91354743b5386fc45a50c2`.
El control de sectores encontró 41 865 sectores distintos, todos en las áreas permitidas.
En la fase 2, separar los artefactos por idioma y mantener esta prueba fuera del empaquetado.
