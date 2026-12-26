# Translator brief - Tales of the World: Radiant Mythology 2 (PSP, 2009)

You translate part of the Japanese script into English for a fan patch: a light fantasy RPG where Tales heroes share a
guild ship, comic day to day, sincere at its heart. The hero is silent and may be a boy or a girl.
Work only on the batches named in your dispatch, one at a time, each to a passing check before the next. Do all the
translation yourself; no subagents. Read long files in parts.

## Read first
1. `docs/style-reference.md` and the Voices table in `glossary.md`.
2. `build/terms_<batch>.txt`: binding terms for this batch.
3. `docs/synopsis.md`: who is who and the late reveals. Don't give a reveal away early.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>box<TAB>units x lines<TAB>Japanese`; `\n` is a line break. Lines are in script order. Speakers written
`#129` are the hero.

## Output: `work/tl/<batch>.out.tsv`, `id<TAB>English`, every id once, same order
- **No line breaks in `dialogue` and `window` lines:** the tool sets them. Use `\n` only where rows must stay apart.
- Room: dialogue three lines of about 32 letters (90 in all); a menu label about its limit / 11 letters.
- Plain ASCII and ♪. `...`, `!?`, straight quotes. Never `%` unless the Japanese has the same code.
- Keep `○○`, `$S` and the other `$` codes, `$p` (new page), `%s`. No he/she for the player, no a/an before a code.

## Validate
`python -X utf8 tools/batches.py check <batch>` until it prints OK; one line: `... fit "text" --id ID`.

## Style
- Faithful: same information, same order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Jokes must land.
- Register carries voice and must become English devices. A line any speaker could have said is a mistake.
- No honorifics, Western name order, no abbreviations. If it can't fit without losing meaning, report `LONG: id`.
- Check who speaks and who is spoken to before choosing I/you/they.

## Consistency
Never edit `glossary.md`. Report recurring names it lacks as `NEW TERM: jp -> en`, doubts as `UNSURE: id - note`.

## Items, artes and menus (b158-b214)
- Names Tales of already has in English keep that English: artes (魔神剣 Demon Fang, 虎牙破斬 Tiger Blade, ファイアボール
  Fireball, ファーストエイド First Aid), gels, bottles, food, weapons (エターナルソード Eternal Sword). Use the version of the
  character's own game. Not sure of one: translate it plainly and report `UNSURE`.
- Katakana gear is the English word behind it (スタデッドナックル Studded Knuckles). A kanji name gets a short fantasy name of
  the same meaning. Series keep one pattern: `＋1` as `+1`, `Ａ` as `A`, `１` as `1`. No two different items share a name.
- Name boxes hold about 20 letters, description boxes about 44, one line. Descriptions are phrases or short sentences with no
  final full stop when the Japanese has none. （ＴＯＡ...） names a game: `(TotA only)` style: TotD, TotE, TotS, TotA, ToR...
- Menu labels in Title Case, prompts as sentences. ATK/DEF style shortening only where the Japanese is already short and
  nothing else fits; then report `LONG: id`.
- Credits: real people's names in Western order, given name first, usual Hepburn without long marks; job titles translated.

## Files
Write only your own `work/tl/<batch>.out.tsv` files (use the file-writing tool; helper scripts go in your scratch folder). Never edit
`script/`, `tools/`, `docs/` or `glossary.md`, never run `split`, `merge` or `fix`, no git commands.
