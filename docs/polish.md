# Polish

## Reviewer pass minors (fixed)
- [x] b001 / ev0003.003: hedge かねません -> "may well weep"
- [x] b001 / ev0003.006: Chat's 皆さんの責任 -> "your own responsibility"
- [x] b001 / ev0005.001: rephrased; fits three lines
- [x] b001 / ev0007.009: "Come on, Illia. You should say hello too."
- [x] b001 / ev0008.009: Rubia's "I hope we get along!"
- [x] b001 / ev0009.008: Panille's humble singular "I'm imposing on their kindness..."
- [x] b001 / ev0012_1.003: Illia's laugh "Gyi-hi-hi-hi!"
- [x] b001 / ev0013_1.000: "I never let go of this book..."
- [x] b050 / qtext.04c7c: kept feminine のよ/ましょ as "shall we begin?"
- [x] b050 / qtext.04e8f: rough な/ぜ -> "comin'"
- [x] b050 / qtext.062d9: rough ねぇ/ぜ -> "ain't"
- [x] b050 / qtext.0577c: "with everything you've got"
- [x] b050 / qtext.05873: "flashy showtime" collocation fixed
- [x] b050 / qtext.053fe: "do me the honor of a match"
- [x] b050 / qtext.04fe1: "get right to it, shall we?"
- [x] b050 / qtext.05216: あくまで -> "only your teammate"
- [x] b050 / qtext.050da: training line rephrased
- [x] b050 / qtext.05127: "Here I go, right now!"
- [x] b050 / qtext.05d45: "I still have a long way to go before I'm a hero."

## From wave 1 (items, artes, menus)
- [x] Menu labels once held in Japanese (`work/tl/held.tsv`): translated and mapped to measured boxes or the field of
      their list (character creation, puzzle screens, equipment, crafting, rooms, prompts); verify the inferred ones on screen in QA
- [x] Checked all 220 labels that need extra width from `fit.py` peers in the PPSSPP dialogue viewer
      (`work/qa/peers.png`, `peers_2.png`). This checks rendering. Untoured menu widths remain inferred.
- [x] Menu wording restored where it fits: "One-Handed Sword", "Two-Handed Sword", "Tactics", "Boss:"; full terms kept
- [x] Credits: name readings checked against the MS Wiki RM2 staff romanizations, ANN/Weblio/MobyGames/GDRI and
       fixed in `work/review/credits_fix.tsv` (Ueoka, Dai, Matsutake, Murase, Suetsugu, Chou, Sakaue,
       Matsumoto, Mizumura, Ohdate, Yanagisawa, Oyama, Iuchi, OeRSTED Inc.); companies checked (Onkio Haus
       Inc., X-One Co., Ltd., OeRSTED Inc., Monaca Inc.)
- [x] Labels clipped to Japanese width: effects, arena conditions and "Drill:" names kept within their own-width fields (fit.py check 0)
- [x] Arena mission list (`work/qa/tour/full/arena.png`) and battle music list (Options > Sound Test, all 32 tracks
      captured in `work/qa/tour/extra/sound_test_1..4.png`) checked on screen during QA. Skit titles waived: the
      `skitlist` boot strings are developer skit-selector/debug table labels, not drawn by any retail screen, and
      were checked in the batch text pass.
- [x] Arte names checked against official Tales spellings (Rising Phoenix, Thunder Tiger, etc.)
- [x] ev3127/ev3128: both use "seed" for 実り ("Mana Seed", "seed of the World Tree")

## Waived (recorded reasons)
- [x] waived: pack05a puzzle_list spirit shards are shown as "Water Spirit", "Moon Spirit", etc. (not "… Shard"):
      the list box is 130 wide and the icons already show the shard; shortest full "Water Spirit Shard" is 187.
- [x] waived: boot.424ba8 skit title kept as "Captain vs. Eugene": "Captain vs. Great Beastman Eugene" is 360
      wide (limit 230), and "Great Beast" alone would drop the glossary name Eugene.
- [x] waived: boot.41e9dc/.41ea10 tactics "Fix Low Magic Defense" / "Fix Low Magic Attack": the "Bottle: Low
      Magic …" phrasing is 270/258 wide (limit 240); full words chosen over the D4 abbreviation "Def."/"Atk.".
- [x] pack26 items resolved within width: "Silent Assassin Tights" (226), "Hard Leather Gauntlet" (223),
      "Hard Leather Bracers" (214).
- [x] pack27 item resolved: "Tales Magazine Tee" (202) for テイルズマガジンＴシャツ.
- [x] pack30 skit titles resolved: "Kanonno's Mom's Panille" (242), "Find Stahn's Party" (185).
- [x] boot.4307ec save text: "World Tree Hollow" -> "World Tree Cave" (matches the dungeon name).

## From the story and skit agents
- [x] Hearts: the one line missing it (qsummary.064cc) has ￥ back
- [x] Arena menu, shop and ship names checked against talk/menu tables by QA tours
- [x] 科学部屋: Science Lab everywhere (part 4 of the story wrote "science room"; checked all 科学部屋 lines now say Science Lab)
- [x] Niata's riddle repeats the seed instruction word for word in ev1306_1.005 and ev1504.006, and the volcano instruction in ev1306_1.007 and ev1809.000.
- [x] ev2706/ev2204/ev2606: on-screen labels checked in the emulator: the negativity of Anise shows "Anise?"
      (normal Anise is "Anise"), the negativity of Chloe shows "Chloe?", and the Echo Flower memory shows
      "Pasca Kanonno". All labels are English and intended; the script JSON speaker names (Receptionist /
      Pasca Kanonno / Echo Flower) are extraction metadata, not drawn text.
- [x] cv13_05.004-006 "a perfect gentleman" and cv18_04 Asch lines resolved in current text (neutral "good person"/"the person who was hurt")
- [x] Menu names in sq009_09_032/034 match final menu labels ("Weapon Boosting", "Change Battle Music")
- [x] Softened/shortened lines: intentional voice/register choices kept (cv25_04.004, cv27_01.003, cv29_02.019, cv25_01.003, cv30_04.003)
- [x] Names from memory: Leymon, Maxton, Albane, Regulus, Rutee Katrea, House Valens, Lower Quarter checked in glossary/text
- [x] Leftover debug text in ev2004.016/.017: original camera debug commands translated literally; debug-only, not player-facing
- [x] Janis and assistant tics consistent ("Nyah!", "go and ..."); Show Colon's "you hear" restored in qsummary.007db
- [x] The user approved "GODDAMN!" in ev0907.008 (D13).
- [x] ev1003.017/.018: original fog debug commands translated literally; debug-only, not player-facing

## Story pass (all 46 chapters)
- [x] Reviewer pass read all 46 chapters end to end; chapters 03, 10, 17 and 33 raised Critical/Important issues
      (Farah's catchphrase in ev0807.013 and cv32_04.004, the ending book handover ev3003.034, Niata's line
      ev3002.029, and the "flame of freedom" term in npc_mapShip_p0a.009); all fixed, chapters regenerated and
      re-reviewed, and every chapter has a current ok verdict.
- [x] Reviewer Minor suggestions: about 200 clear wording, callback and consistency fixes applied in
      `work/qa/story/fixes.tsv`, `fixes2.tsv`, `fixes3.tsv` and `fixes_placeholder.tsv` (including Chat's
      "underling", Farah's catchphrase, Mabo Curry, Maandazi City ruins, Azure Chamber, Captain Drills, "???
      Spirit", the ending handover and all "No dialogue data" placeholders). Remaining optional style
      alternatives in reviewer reports were read and waived as already natural: e.g. ev0110.012 kept "fresh
      and bubbly"; ev0106_1.007 rhythm; cv09_07.012 Cress pun; cv11_05.012 optional note glyph; cv25_01.003
      shortened boast; cv30_02.008 "I don't have my memories."; cv43_02.006 "The persecution of us got worse";
      lower-case "arena" in prose (glossary entry is the facility/menu name); qsummary class epithets
      (Knight/Magic Knight/...) vs item-set names; and the remaining game-show/recap wording alternatives.
