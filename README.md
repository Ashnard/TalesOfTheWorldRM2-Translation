# Tales of the World: Radiant Mythology 2 — English translation (PSP)

An unofficial English fan translation of **Tales of the World: Radiant Mythology 2**, a 3D action RPG crossover released for the
PlayStation Portable in Japan in 2009. The story, skits, side quests, menus, items, artes, redrawn textures and subtitles for
the voiced movies are all in English.

> [!WARNING]
> **English 1.0 · Final release.** Back up your saves before playing. Use the checksums below to distinguish this build from earlier packages.

This branch contains the English source. [1.0 release notes](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/blob/main/docs/releases/v1.0.md) · [Español latinoamericano](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/tree/es)

## Download the 1.0 patch

[English (ZIP)](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/releases/download/v1.0-en/TalesOfTheWorldRM2_EN_v1.0.zip) · [Latin American Spanish (ZIP)](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/releases/download/v1.0-es-419/TalesOfTheWorldRM2_ES419_v1.0.zip)

Apply one patch to a clean Japanese ISO (`ULJS00175`, v1.01). Please [report issues](https://github.com/Ashnard/TalesOfTheWorldRM2-Translation/issues) with a screenshot, steps to reproduce and your emulator version.

## Screenshots

| | | |
|:-:|:-:|:-:|
| ![Title screen](docs/screenshots/01_title.png) | ![Story dialogue with Philia](docs/screenshots/02_story.png) | ![Item menu](docs/screenshots/03_menu.png) |
| ![Battle against Otaota](docs/screenshots/04_battle.png) | | |

## How to play

You need your own clean dump of the Japanese game. No patched disc image is included here.

1. Extract `TalesOfTheWorldRM2_EN_v1.0.zip`. It contains the patch and this README.
2. Check your Japanese ISO against these values:
   - **Size:** 1,066,598,400 bytes
   - **CRC32:** `9B3ED950`
   - **MD5:** `d9d7e0b0c0362a365f08e68163265a77`
   - **SHA-1:** `02ca9a344c7e76d080bc110aaad9447248bbf220`
3. Install [xdelta3](https://github.com/jmacd/xdelta) and make sure it is on your command line.
4. Open a terminal in the folder containing your Japanese ISO and run the command below, adjusting the input filename if
   needed. Use a new file for the output.

   ```
   xdelta3 -d -B 1066598400 -s "Tales of the World Radiant Mythology 2 (JPN).iso" TalesOfTheWorldRM2_EN_v1.0.xdelta tow_rm2_en.iso
   ```

5. Verify the patched image before playing:
   - **Size:** 1,076,488,192 bytes
   - **CRC32:** `963C7CFF`
   - **MD5:** `de35a85493331c4121aed114defe1c6e`
   - **SHA-1:** `71c79ddc3367cc8e9fb9d2b03525843091db4442`
6. Load `tow_rm2_en.iso` in [PPSSPP](https://www.ppsspp.org/) (2.0.2 was tested) or on a PSP with custom firmware, then
   start a new game.

Keep your original dump untouched. Do not patch an already patched ISO or stack patches. In-game saves from the original
Japanese release may not carry over after patching, and emulator savestates are tied to the emulator version. Start a new
game on the patched image.

## About the game

*Tales of the World: Radiant Mythology 2* is an action RPG set in the world of Granide. You create a silent hero (boy or
girl) who falls from the sky onto the guild ship Van Eltia, joins the guild and takes on quests while meeting characters
from across the *Tales* series. Explore towns and dungeons, change classes, craft items, gather party members and follow
the story through skits, quests and voiced cutscenes.

The original game was Japan-only and has Japanese voice audio. This patch adds an English script and English subtitles
for the voiced movies.

## What's translated

- All 32,018 script strings: main story, skits, side quests, Game Show episodes, NPC and map dialogue, quests, menus,
  items, artes, titles, enemies, tutorials, system text and staff credits.
- Text drawn into textures: common menu headers, puzzle help pages, the "Meanwhile" card, Golden Victory banners and the
  mercenary card artwork.
- English subtitles burned into the six voiced movies (`ev0012`, `ev0013`, `ev0709`, `ev2811`, `ev3002`, `ev3003`),
  including the "One month later" card in the epilogue.
- Names, artes and terms follow the official English *Tales* releases where they exist; honorifics are dropped and names
  are in Western order.
- The opening song movie is left as it is in the original game.

## Known issues and notes

- A rare loading-race crash with the forest monster `bst020` also happens with the original disc under emulation. It
  depends on timing and is not a translation change.
- A debug-only crash after jumping from the developers' chapter menu to chapter 28 is a limitation of the chapter-warp
  debug tool, not normal play.
- The patch was tested in PPSSPP only; real PSP hardware was not available for testing. PPSSPP uses its own stand-in for
  the PSP system font, so text spacing on hardware may differ slightly.

## Building from source

From the repository root, put your clean Japanese ISO at `iso/Tales of the World Radiant Mythology 2 (JPN).iso` and use
Python 3.12 or newer.

```sh
python -X utf8 tools/check.py    # run the checks and tests
python -X utf8 tools/build.py    # write build/tow_rm2_en.iso
```

The English script is in `script/`, redrawn textures in `gfx/`, and technical notes in `docs/re/`.

## Credits

- **Translation and hacking:** [Ashnard](https://github.com/Ashnard)
- **Original game:** Alfa System and Namco Bandai Games
- **Original character designs:** Mutsumi Inomata and Kōsuke Fujishima
- **Fonts used in redrawn graphics:** Liberation Sans, Barlow Condensed and Bangers (SIL OFL 1.1)

This is an unofficial fan project, not affiliated with or endorsed by Bandai Namco or the other rights holders. The game,
its characters and its artwork belong to their owners. The tools and the English translation are available under the MIT
License (see `LICENSE`); that licence does not cover the game or its artwork. Please do not share patched disc images.

*Made with AI:* the translation, tools and redrawn graphics were created with Anthropic's Claude under human direction and
checked with automated text, width and emulator QA passes. No human Japanese-speaking review was completed.
