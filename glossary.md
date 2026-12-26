# Glossary - Tales of the World: Radiant Mythology 2

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.
Status: pilot, not yet approved by the user.

## Rulings (options and reasons in docs/decisions.md)
- Honorifics dropped, tone carried by wording; Western name order (D1).
- Names: official English Tales names; Hepburn only when none exists (D2). Credits in English letters (D3).
- No abbreviations (D4).

## Style rules
- Plain ASCII, plus ♪. `…` -> `...`, `！？` -> `!?`, 「」 -> `"..."`, `〜` -> stretched letters or an exclamation mark.
- Never `%` in dialogue (the game reads it as a format). A heart is `￥` in the game's encoding.
- `○○` is the player's name: keep it, no pronoun he/she for the player.
- Leave line breaks out of dialogue: `tools/batches.py` sets them. Three lines of about 34 letters.

## Characters
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| カノンノ | Kanonno |  |  | Canonno |
| パニール | Panille |  | no official English; as on Wikipedia | Panir, Paneer |
| チャット | Chat |  | girl, captain, says ボク; the English avoids pronouns |  |
| イリア | Illia |  | same | Iria |
| リッド | Reid |  |  | Rid |
| キール | Keele |  |  | Kiel |
| ファラ | Farah |  |  |  |
| ルカ | Ruca |  | no English release of the game; common spelling | Luca |
| ルビア | Rubia |  |  |  |
| カイウス | Caius |  |  |  |
| カノンノ・イアハート | Kanonno Earhart |  |  |  |
| リッド・ハーシェル | Reid Hershel |  |  |  |
| ファラ・エルステッド | Farah Oersted |  |  |  |
| キール・ツァイベル | Keele Zeibel |  |  | Zeivel |
| ルカ・ミルダ | Ruca Milda |  |  |  |
| イリア・アニーミ | Illia Animi |  |  |  |
| ルビア・ナトウィック | Rubia Natwick |  |  |  |
| カイウス・クオールズ | Caius Qualls |  |  |  |

## Places
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| バンエルティア号 | Van Eltia |  | the ship |  |
| 機関室 | Engine Room |  |  |  |
| 操舵室 | Bridge |  |  |  |
| 甲板 | deck |  | label: Deck |  |
| 世界樹 | World Tree |  |  |  |
| アメールの洞窟 | Amer Cave |  | place names here are sweets and drinks |  |

## Items / skills / terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| ディセンダー | Descender |  |  |  |
| クエスト | quest |  |  |  |
| ギルド | guild |  |  |  |
| 海賊見習い | Novice Pirate |  | title |  |
| ワールドマップ | World Map |  |  |  |

## Voices (from the pilot)
| Who | Japanese | English |
|---|---|---|
| Kanonno | gentle, のね/の | warm, simple sentences, "Say," |
| Panille | motherly, ですの/ねェ | "Oh my!", "you know", "Goodness" |
| Chat | です/ます, ボク, 子分 | polite and self-important, "Now then", "underling" |
| Keele | だろ/ぼく, lecturing | full sentences, "In other words", "Hmph" |
| Reid | だよな/ねぇ | lazy contractions, "ya", "I guess" |
| Farah | でしょ/イケる | upbeat, "right?", "we can do it!" |
| Illia | じゃん/っての | bratty, capitals for stress, "Ugh" |
| Ruca | で、でも… | stammers, polite, trailing off |
| Rubia | teasing | sweet with a sting |
| Caius | 〜だよっ | flares up easily |
