# Tales of the World: Radiant Mythology 2 · Español latinoamericano

Fuente española verificada en PPSSPP. **Todavía no hay un parche en español.** La traducción partirá del japonés
y usará la versión inglesa 1.0 como referencia. El objetivo es aplicar un solo parche al disco japonés.

- [Plan y criterios de aceptación](PLAN.es-419.md)
- [Piloto de 120 entradas para revisión](docs/es-419/piloto/revision.html)
- [Pruebas de la fuente y capturas](docs/es-419/fuente.md)
- [Flujo de traducción y pruebas de los tres borradores](docs/es-419/flujo.md)
- [Estado de la traducción](docs/es-419/status.json)
- [Propuesta de estilo y términos](docs/es-419/estilo.md)

## Referencia histórica de la versión inglesa 1.0

The instructions below apply only to the English patch.

Unofficial English fan translation of **Tales of the World: Radiant Mythology 2** (PSP, Namco Bandai Games, 2009, ULJS00175, version 1.01). Patch version **1.0**.

The ZIP contains the xdelta3 patch and this README. You need your own copy of the game.

## Requirements

- Your own clean Japanese disc dump: **1,066,598,400 bytes**, CRC32 `9B3ED950`, MD5 `d9d7e0b0c0362a365f08e68163265a77`, SHA-1 `02ca9a344c7e76d080bc110aaad9447248bbf220`.
- **xdelta3** installed separately and available on your command line.
- A PSP emulator or PSP. The build was tested in **PPSSPP**; real PSP hardware was not available for testing.

## Patch

Extract the ZIP into the folder containing your Japanese ISO. Open a terminal there and run the following command, adjusting the input filename if needed. Use a new file for the output.

```
xdelta3 -d -B 1066598400 -s "Tales of the World Radiant Mythology 2 (JPN).iso" TalesOfTheWorldRM2_EN_v1.0.xdelta tow_rm2_en.iso
```

Verify the new image before playing. It should be **1,076,488,192 bytes**, CRC32 `E8E004B5`, MD5 `7c79cf28e35d88d9bec8a8309b7189b9`, SHA-1 `fa4032ebee6154f20a1fca90f50c7ed418fc5846`. Keep the original dump untouched.

## What is translated

- Every one of the 32,018 script strings: main story, skits, side quests, Game Show episodes, NPC and map dialogue, quests, menus, items, artes, titles, enemies, tutorials, system text and credits.
- Redrawn English textures: common menu headers, puzzle help pages, the "Meanwhile" card, Golden Victory banners, and the mercenary card artwork.
- English subtitles burned into the six voiced movies (`ev0012`, `ev0013`, `ev0709`, `ev2811`, `ev3002`, `ev3003`), including the English "One month later" card in the epilogue. The opening song movie is left unchanged (ruling D10).
- Speech bubbles, names, quest text and credits follow the official English Tales names where they exist; honorifics are dropped and names are in Western order.

## Notes and known issues

- Save from the original Japanese release may not carry over after patching; start a new game with the patched image.
- A rare loading-race crash with the forest monster `bst020` was also observed with the original disc under emulation; the debug tour retries it. It is not a translation change.
- A debug-only crash after jumping from the developers' chapter menu to chapter 28 is a limitation of the debug tool, not normal play.
- The translation was produced with AI assistance (Claude by Anthropic) and checked with automated text/width/QA gates, read-only review passes and emulator screenshots.

## Repository / tooling

The source repository includes the extraction/insertion tools, review records (`docs/`), and the full check pipeline (`python -X utf8 tools/check.py`). Tools are MIT-licensed (see `LICENSE`); the game and its original text belong to their respective owners. This project is not affiliated with Bandai Namco.
