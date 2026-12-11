# Glossary - Tokyo Majin Gakuen: Gehouchou

Binding for every translator and reviewer. Translators propose additions as `NEW TERM:` lines; only the controller
edits this file (`tools/batches.py merge` appends batch `spk:` rows to the Speakers table by itself).

## Rulings (asked of the user once; options and reasons in docs/decisions.md)
- Honorifics: kept, hyphenated (-san, -dono, -sama, -kun, -chan, -sensei). Name order: Western (given name first).
  Titles stay English words (Lord, Master, Sensei only as a suffix).
- Romanisation (D33, replaces D2's Hepburn): the prequel patch's (tokyo-majin-gakuen-kenpuuchou-psx) anime style, long
  vowels written out, from the game's own readings (`DATY/SHOP/EQUIP2.MFP` roster, page furigana): おう -> ou,
  うう -> uu, おお -> oo (遠野 = Tohno), ん before a vowel -> n'. Kept: Tokyo, Kyoto, Osaka, Edo and English loanwords
  (shogun, daimyo, ronin, ryo); staff credits keep their own spellings. Characters both games share are spelled as
  the prequel spells them (Hiyuu, Houraiji, Munetaka Yagyuu, Kishuu Kozunu, Ryuu); its terms too (Kidoushuu,
  Kouryuu, Genin, my lord). Map used for the switch: work/romaji/map.tsv (tools/rename.py).
- Credits: English.
- Register: Bakumatsu Edo (1860s). Plain modern English, no thee/thou; light period flavour through words (ronin,
  shogunate, magistrate, ryo, sake), never through fake archaism. Each character keeps a voice (docs/style-reference.md).
- Sound effects: *Clang!* style is not used in dialogue; onomatopoeia becomes an action word or is dropped.
- Abbreviations: full names and terms everywhere, engine work before shortening (D4).

## Style rules
- Punctuation map: 「」 -> "...", 『』 -> '...' (titles: plain), ・・・ / … -> ... , ――― / ― -> — (one em dash; a line
  cut off ends with "—"), ！？ -> ?!, ッ at the end of a cry (あッ) -> "Ah!" or "Ah—", 〜 / ー stretch -> repeat a
  letter ("Nooo") sparingly.
- One space after sentence punctuation. Plain ASCII plus … — é è only (the font has nothing else).
- `{pm}` / `{pn}` / `{pa}` = the player's names, `{prNN}` = an address form ("Tatsuto-san", "Boss"): keep them as
  they are, never add a suffix to them yourself (the form already holds it).
- Line breaks: do not place any; the merge wraps at 36 letters. ` / ` forces a break (poems, lists, a pause).
- Window budget: 2 lines of 36 letters (72) per page; one continuation page is allowed (144 letters) when the
  meaning needs it. Shorter is better: most pages should fit 72.
- Kanji furigana in the batch show as 漢字《かな》: translate the meaning; when the reading is a deliberate twist
  (力《ちから》, 主《あるじ》, 風祭《ぼうや》 = Kazamatsuri called "the brat"), the English carries the reading's sense.

- Small coin 文 -> mon ("Fifty mon"); not a check term (文 is in too many words).

## Characters
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 緋勇 / 龍斗 | Hiyuu / Tatsuto | | protagonist's default name; in text he is {pm}/{pn} | |
| 蓬莱寺 / 京梧 | Houraiji / Kyougo | | Kyougo Houraiji, swordsman | Kyogo |
| 美里 / 藍 | Misato / Aoi | | Aoi Misato | |
| 醍醐 / 雄慶 | Daigo / Yuukei | | Yuukei Daigo, warrior monk | Yukei |
| 桜井 / 小鈴 | Sakurai / Kosuzu | | Kosuzu Sakurai, archer | |
| 涼浬 | Suzuri | | | |
| 紅影 | Akakage | | | |
| 黒影 | Kurokage | | | |
| 桃影 | Momokage | | | |
| 真那 | Mana | | | |
| 梅月 | Baigetsu | | Baigetsu Kasumi (surname 霞 = also the word "haze": not a check term) | |
| ほのか | Honoka | | | |
| 織部 / 葛乃 | Oribe / Katsuno | | Katsuno Oribe | Kuzuno |
| 支奴 / 洒門 | Shido / Shamon | | Shamon Shido | |
| 桧神 / 美冬 | Hinokami / Mifuyu | | Mifuyu Hinokami | |
| 劉 | Ryuu | | Chinese youth; the game reads it りゅう (D2); 客家封龍 -> the Hakka Fenglong clan; Chinese lines in pinyin ("Ni hao!"), but his Cantonese ruby phrases romanized as Cantonese: M goi (thanks), Joigin (bye), M hou yi si (sorry), San nin hou (happy new year), Ding nei go fai | |
| 是怨 | Zenon | | Shido's name as Munetaka's servant (SC_S/132); 霊珠 -> spirit orb | |
| 童В | Tanki | | Ryuu's monkey (garbled glyph, ruby タンキー) | |
| 仙道 | xiandao | | Ryuu's art; 仙道士 -> xiandao adept; 神仙道 -> the immortals' way; 仙境 -> land of immortals | |
| 九角 / 天戒 | Kozunu / Tenkai | | Tenkai Kozunu (reading こづぬ) | Kuzumi |
| 桔梗 | Kikyou | | | |
| 九桐 / 尚雲 | Kudou / Shouun | | Shouun Kudou | |
| 風祭 / 澳継 | Kazamatsuri / Okitsugu | | Okitsugu Kazamatsuri | |
| 御神槌 | Mikazuchi | | | |
| 弥勒 / 万斎 | Miroku / Bansai | | Bansai Miroku | |
| 奈涸 | Nagare | | | |
| 壬生 / 霜葉 | Mibu / Souha | | Souha Mibu | |
| 們天丸 | Montenmaru | | | |
| 雹 | Hyou | | | |
| 泰山 | Taizan | | | |
| 火邑 | Homura | | | |
| クリス | Chris | | | |
| 比良坂 | Hirasaka | | | |
| 嵐王 | Ran'ou | | | Rano |
| 時諏佐 / 百合 | Tokisuza / Yuri | | Yuri Tokisuza, Ryuusenji's mistress, founds the Ryuusengumi (SC_S/23) | |
| 遠野 / 杏花 | Tohno / Kyouka | | Kyouka Tohno, broadsheet writer (Tales of Wonder) | |
| 御厨 | Mikuriya | | | |
| 円空 | Enkuu | | | |
| 風々斎 | Fuufuusai | | Fuufuusai Sokoyama (損山 そこやま), shogunate escort on the Osaka ship (SC_S/61); laid-back Edo uncle, "Now, don't be like that", "my tongue slipped"; quotes Katsu on America | |
| 龍馬 / 坂本 | Ryouma / Sakamoto | | Fuufuusai's acquaintance (SC_S/61) | |
| 武流 | Takeru | | | |
| 花音 | Kanon | | | |
| 犬神 | Inugami | | the "Unshaven Man" of the Kusuya scene (SC_S/21), lives in the row house | |
| 十郎太 | Juurouta | | | |
| お凛 | Orin | | | |
| 柳生 / 宗祟 / 宗崇 | Yagyuu / Munetaka | | Munetaka Yagyuu (the game spells 宗祟 and 宗崇) | |
| 十兵衛 | Juubei | | Juubei Yagyuu | |
| 百鬼 | Nakiri | | Youdou Nakiri (妖堂), shogunate's hired torturer "Sensei" (SC_S/162); manic stretched speech, "the great me" (俺サマ), "Ihhihihi!" | |
| 松平 / 容保 | Matsudaira / Katamori | | Katamori Matsudaira | |
| 崑崙 | Konron | | | |
| 与助 | Yosuke | | | |
| 美弥 | Miya | | | |
| お葉 | Oyou | | | |
| ピセル | Pisel | | | |
| ヴラド | Vlad | | | |
| 真由 | Mayu | | | |
| 蜉蝣 | Kagerou | | | |
| 金剛 | Kongou | | | |
| お政 | Omasa | | | |
| 安倍 / 晴明 | Abe / Seimei | | Abe no Seimei | |
| サマエル | Samael | | | |
| ケムエル | Kemuel | | | |
| 榊 | Sakaki | | | |
| 黒蝿翁 / 黒蠅翁 | Kokujou-ou | | | |
| 又一郎 | Mataichirou | | | |
| 徳川 / 家茂 | Tokugawa / Iemochi | | Iemochi Tokugawa, 14th shogun | |
| 沖田 / 総司 | Okita / Souji | | Souji Okita | |
| 神夷 / 京士浪 | Kamui / Kyoushirou | | Kyoushirou Kamui | |
| 麟太郎 | Rintarou | | Rintarou Katsu (surname 勝 = also "win": not a check term) | |
| ジェフ | Jeff | | | |
| 惣洲 | Soushuu | | Soushuu Mikuriya, Arson and Theft Patrol (火附盗賊改) | |
| 良仁 | Ryoujin | | Ryoujin-sensei, Dutch-studies doctor Misato works for | |
| 小五郎 | Kogorou | | Kogorou Katsura (桂), Renpeikan head student | |
| お花 | Ohana | | teahouse girl (SC_S/11) | |
| 千手の支奴 | Thousand-Hands Shido | | Shido's nickname | |
| 茂保衛門 | Mohoemon | | Mohoemon Sakaki, inspector (与力) of the Arson and Theft Patrol; effeminate, "Ohhh ho ho ho!" | |
| 京さん | Kyo-san | | what Oyou calls Kyougo | |
| 但馬守 | Lord Tajima | | Munenori Yagyuu's title; 但馬守殿 -> Lord Tajima (SC_S/302) | |
| 三厳 | Mitsuyoshi | | Juubei Yagyuu's given name; 三厳様 -> Mitsuyoshi-sama | |

## Places
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 江戸 | Edo | | | |
| 龍泉寺 | Ryuusenji Temple | | | |
| 内藤新宿 | Naitou-Shinjuku | | | |
| 鬼哭村 | Kikoku Village | | | |
| 那智滝 | Nachi Falls | | Kikoku sacred site, named after Kumano's falls; caption "Nachi Falls" | |
| 双羅山 | Mount Futara | | Kikoku sacred site (Nikkou's 二荒山 / 男体山 -> Mount Futara / Mount Nantai) | |
| 夜氏之杜 | Yoshi Grove | | Kikoku sacred site (after 吉野森 -> Yoshino Forest, 吉野山 -> Mount Yoshino) | |
| 鬼岩窟 | Oni Cave | | Kikoku sacred site, said to lead to the Land of the Dead (黄泉) | |
| 仙台堀 | Sendai Canal | | Kanda cut dug on the Date lord's orders; caption "Sendai Canal—9 p.m." (SC_S/161) | |
| 神田明神 | Kanda Myoujin | | god 平将門 -> Taira no Masakado; 神田祭り -> the Kanda Festival; 黒衣の宰相 -> the Black-Robed Chancellor | |
| 伝通院 | Denzuuin | | Tokugawa family temple (菩提寺); 千姫 -> Princess Sen | |
| 礼拝堂 | chapel | | Mikazuchi's chapel in Kikoku; 大浦の天主堂 -> the Cathedral in Ooura | |
| 新撰組 | Shinsengumi | | 壬生の狼 -> "Wolves of Mibu"; 局中法度 -> the Articles of the Corps; 一番隊 -> First Unit; 局抜け -> desert(ing) the corps; 屯所 -> headquarters | |
| 芹沢 / 鴨 | Serizawa / Kamo | | Kamo Serizawa, former Shinsengumi leader, ghost on the Sanjou riverbed (SC_S/62); 芹沢はん -> Serizawa-han | |
| 近藤 / 勇 | Kondou / Isami | | Isami Kondou, Shinsengumi leader | |
| 会津 | Aizu | | Matsudaira's domain; 京都守護職 -> Protector of Kyoto | |
| 天然理心流 | Tennen Rishin-ryuu | | Okita's sword style | |
| 太郎坊 | Tarou-bou | | tengu of Mount Atago (愛宕山) | |
| 幕府 | shogunate | | | |
| 久寿屋 | Kusuya | | soba shop, Naitou-Shinjuku | |
| 練兵館 | Renpeikan | | dojo, Sanbanchou | |
| 臥龍館 | Garyuukan | | dojo, Yotsuya-mitsuke (Hinokami) | |
| 甲州街道 | Koushuu Road | | | |
| 小石川療養所 | Koishikawa Clinic | | caption "Koishikawa Clinic—Night"; 老先生 there = "the old doctor"; 代理の先生 = stand-in doctor | |
| 大蛇屋敷 | Serpent Mansion | | ruined bannerman's house by Soukeiji (宋慶寺), SC_S/162; Mikazuchi raises its snake's curse as a plague | |
| 宗慶寺 | Soukeiji Temple | | with the Gokurakusui (極楽水) spring | |
| 瓦版 | broadsheet | | | |
| 織部神社 | Oribe Shrine | | Katsuno's shrine, toward Umeda Village (梅田村); 爺様 there = "Grandpa" | |
| 郷蔵 | storehouse | | "the village storehouse" in dialogue (rice-tax store); caption "Storehouse—6 p.m." (24 limit) | |
| 青雲寺 | Seiunji Temple | | 《ひぐらしの里》 -> "the Village Where Day Slips Away"; 長屋通り caption -> "Row House Lane" | |
| 長命寺 | Choumeiji Temple | | sakura mochi; 長命水 -> the Choumei Water ("long-life water"); 寺島村 -> Terajima Village; 竹町河原 -> Takechou Riverbank; 本所石原町 -> Honjo Ishiwara-chou | |
| 秋月 | Akizuki | | star-reading family (星詠み -> star-reading); 御門 -> Mikado (family) | |
| 九角 / 鬼修 | Kozunu / Kishuu | | Kishuu Kozunu; 静姫 -> Princess Shizu, 家慶公 -> Lord Ieyoshi, 等々力 -> Todoroki, 鬼道 -> Kidou (the demonic art) | |
| 岡っ引 | okappiki | | Yosuke's job | |
| 長屋 | row house | | where Kyouka and Shido live | tenement |
| 萩原屋 | Hagiwaraya | | Oyou's house in the Yoshiwara; caption "Hagiwaraya—9 p.m."; 大門 -> Great Gate; 遊女 -> courtesan | |
| 小日向 | Kohinata | | in Koishikawa; caption "Kohinata—Inoue Mansion" | |
| 切支丹屋敷 | Christian Mansion | | Inoue Masashige's prison for Christians (SC_S/32) | |
| 奉行所 | magistrate's office | | 番所 -> guardhouse, 同心 -> constable | |
| 浅草寺 | Sensouji | | "Sensouji Temple" where it stands alone | |
| 奥山 | Okuyama | | stall district behind Sensouji; caption "Sensouji Temple—Okuyama" | |
| 八丁堀 | Hatchoubori | | constables' quarter, also slang for a constable | |
| 高田村 | Takada Village | | | |
| 神田川 | Kanda River | | | |
| 四谷見附 | Yotsuya-mitsuke | | | |
| 浄閑寺 | Joukanji Temple | | courtesans' burial temple; caption "Joukanji Temple—6 a.m." (SC_S/43) | |
| 投込寺 | Dumping Temple | | Joukanji's other name, in quotes | |
| 飛鳥山 | Asukayama | | cherry-blossom hill; caption "Asukayama—Noon" | |
| 王子 | Ouji | | north of Edo; 王子稲荷 -> Ouji Inari Shrine | |
| 板橋宿 | Itabashi | | post town on the 中山道 Nakasendou Road: "Itabashi Station" alone, "Itabashi" in a list of post towns | |
| 小塚原刑場 | Kozukappara execution ground / Kozukappara Grounds | | "Kozukappara Grounds" only in the 24-letter caption (SC_S/52/139/9) | |
| 如月骨董品店 | Kisaragi Antiques | | the antique shop in Oji (SC_S/51); 如月 -> Kisaragi | |
| 深川 | Fukagawa | | 深川御船蔵 -> Fukagawa Docks (caption) / the shogunate's boathouses (dialogue) | |
| 江戸城 | Edo Castle | | built by Doukan Oota (太田道灌); 鬼門 / 裏鬼門 -> demon gate / back demon gate; 不忍池 Shinobazu Pond, 弁天島 Benten Island, 大川 Ookawa River | |
| 京都 | Kyoto | | 京 alone -> Kyoto too (not a check term: 京さん, 京梧) | |
| 木屋町通り | Kiyamachi Street | | | |
| 池田屋 | Ikedaya Inn | | 旅籠池田屋 | |
| 祇園 | Gion | | 祇樹給孤独園 -> Gijukikkodoku-on; 島原 -> the Shimabara quarter | |
| 三条河原 | Sanjou riverbed | | 三条大橋 -> Sanjou Bridge | |
| 鞍馬寺 | Kurama Temple | | 毘沙門天 -> Bishamonten-sama | |
| 東大寺 | Toudaiji Temple | | 今昔物語 -> the Tales of Times Now Past | |
| 堺 | Sakai | | port in Osaka (大坂 -> Osaka) | |
| 日本橋 | Nihonbashi | | | |
| 薩摩 / 長州 | Satsuma / Choushuu | | 長州征伐 -> the Choushuu campaign; 佐幕 -> pro-shogunate, 倒幕 -> "Down with the shogunate" | |
| 米国 / アメリカ | America / US | | "US" in 米国東インド艦隊 -> US East India Squadron | |
| 両国 | Ryougoku | | by the Ookawa (大川); 両国花火 -> the Ryougoku fireworks; caption "Along the Ookawa—6 p.m." (SC_S/71) | |
| 蛤御門 | Hamaguri Gate | | Homura's Choushuu past (SC_S/232); 御所 -> the palace, 朝敵 -> Enemies of the Court; 桂 / 久坂 -> Katsura / Kusaka | |
| 桑名 | Kuwana | | | |
| 鈴ヶ森 | Suzugamori | | execution ground on the Toukaidou (caption "Suzugamori—7 p.m."); 首洗いの井戸 -> Head-Washing Well | |
| 品川宿 | Shinagawa | | "Shinagawa Station" in dialogue (SC_S/232); caption "Shinagawa Outskirts" | |
| 本所 | Honjo | | 本所七不思議 -> the Seven Wonders of Honjo (SC_S/71/308: Leave-It-Behind Canal, One-Sided Reeds, Tanuki Music, the foot that asks to be washed, Following Clappers 送り拍子木, Unquenchable Lantern, Following Lantern); 本所三笠町 -> Honjo Mikasa-chou | |

## Stat / status terms (UI labels; a list, not a table, so `check` does not bind them: data descriptions split
a term across rows)
- 生命力 -> HP in menus and data; "life force" allowed in story dialogue.
- 行動力 -> AP (not "action power"); 行動力回復 -> "Refresh" in tight effect columns.
- 昏倒 -> Stun / Stunned (status; not "faint(ing)"); "knock out" allowed in skill flavour text.
- 崩し(状態) -> Break / Broken (status; not "stagger"); 体勢を崩す in flavour text -> "unbalance".

## Graphics-only terms (drawn art, `gfx/*.tsv`; a list so `check` does not bind them; script text wins if it differs)
- Episode titles (GRP.MFP cards, EFCEAT title cards; `tools/gfx_episodes.py` EN): 縁 Bonds, 妖變 Uncanny Change,
  白蛇抄 The White Serpent, 付喪 Tsukumo, 刺客 Assassin, 妖洛行 Demon Parade, 夜祭 Night Festival, 月嘯 Howling Moon,
  蛍 Firefly, 紅絢 Crimson, 燧火 Signal Fire, 螺旋 Spiral, 因果 Cause and Effect, 外法 Forbidden Arts, 異端 Heresy,
  情歌 Love Song, 血契 Blood Pact, 群狼 Wolf Pack, 菩薩眼 Bodhisattva Eye, 傀儡 Puppet, 残照 Afterglow, 魔教 Demon Cult,
  慟哭 Lament, 虚空 The Void, 無双 Peerless, 剣客 Swordsman, 呪禁 Curse Seal, 蟲姫 Insect Princess, 前夜 The Eve,
  黄龍 Kouryuu, 真神 Magami, 幻燈 Magic Lantern, 遠雷 Distant Thunder; 第N話 Episode N, 前編/後編 Part 1/2,
  外伝壱話 Side Story 1, 最終話 Final Episode.
- Discs: 陰之章 Yin Chapter, 邪之章 Evil Chapter. Save cards: 無題 Untitled, 不可 Unusable.
- Turn banners: 味方行動 Ally Turn, 敵行動 Enemy Turn, 勝負 Fight!. Battle cards: 勝利条件 Victory Condition; places as
  `gfx/cards.tsv` (e.g. 小塚原刑場 Kozukappara Grounds, 鈴ヶ森刑場 Suzugamori Grounds, 龍泉寺地下 Ryuusenji Temple Basement).
- Hub buttons (the menus draw single-word cells: insert.CELL_X): 予定入力 Set Schedule, 寄り道 Detour (the 寄り道 screen's plaque is EXE text, 6 bytes max), 記録 Save,
  読込 Load, 設定 Setup (graphic: "Settings" shrank in 2 cells), 次の話へ Next Episode, 編成 Formation, 戦闘開始 Start Battle; unused rows 戦場確認 Check
  Battlefield, あらすじ Story So Far, 分岐選択 Choose Branch, 辞書 Book;
  剣戟之間 Hall of Clashing Swords, 闘将!! 拉麺洞 Fight!! Ramen Den.
- Help labels (EFCEAT): 式神弱点 Shikigami Weakness, 五行属性 Five Phases, 技型 Skill Form, 効果力 Effect Power,
  状態不能 Disabled, 支援回復 Support/Heal, 方向キー D-Pad; emotion orbs 愛 悩 喜 友 同 悲 冷 怒 LOVE WORRY JOY PAL PITY
  SAD COLD ANGER. Battle hit sprites (EFCEAT 396): ミス! Miss!, 見切り! Evade! (as the script's Evade skills).

## Items / skills / terms
Preferred renderings, not bound by `check` (short choice options shorten them, e.g. "the puppets"): 霊場 holy
ground, 言霊 kotodama (word-power), 村正 Muramasa, 八門遁甲 the Eight Gates, 神隠し spiriting away, からくり人形
clockwork puppet, おいてけ堀 Leave-It-Behind Canal, 地相占術 geomancy, 短冊 tanzaku, 小柄 kozuka.

| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 鬼道衆 | Kidoushuu | | | |
| 龍閃組 | Ryuusengumi | | the hero's group (cf. Shinsengumi) | |
| 公儀隠密 | shogunate secret agent | | what Tokisuza calls the Ryuusengumi | |
| 綺傳讀賣 | Tales of Wonder | | Kyouka's broadsheet | |
| 式神羅写 | Shikigami Rasha | | Shido's image-projecting paper (and the menu); phase 7 menus must match; 14-letter item-name fields (ITEM_U, SIKI, OMIT_SK, HEN_DAT) use the D23 short form "Shiki Rasha" | |
| 陰陽道 | Onmyoudou | | 陰陽師 -> onmyouji, 五行説 -> Five Phases | |
| 呪禁 | Jugon | | Nakiri's art (SC_S/163); 呪禁道 -> the Jugon arts | |
| 太極 | Supreme Ultimate | | 陰陽相交わり太極となる -> "Yin and yang unite to become the Supreme Ultimate" (golden-haired girl, SC_S/81) | |
| ガンリュウ | Ganryuu | | Hyou's giant puppet (SC_S/82) | |
| 屋形船 | pleasure boat | | the shogun's boat at the River Opening; caption "Pleasure Boat—7 p.m." | |
| 見世物小屋 | freak show / sideshow | | Okuyama / Ryougoku tents; the "mermaid" (golden-haired girl) | |
| 花園稲荷 | Hanazono Inari | | Shinjuku's guardian shrine; caption "Hanazono Inari—Noon" | |
| 吉原細見 | Yoshiwara Guide | | 吉原 = Yoshiwara | |
| 祈祷衆 | Weirdo Clan | | Kyougo's mangling of 鬼道衆 (SC_S/31) | |
| 外法 | Gehou | | the forbidden arts; title 外法帖 = Gehouchou | |
| 式神 | shikigami | | | |
| 方陣 | formation | | | |
| 宿星 | Destiny Star | | | |
| 菩薩眼 | Bodhisattva Eye | | | |
| 鬼道書 | Kidou Book | | plural "Kidou Books"; Himiko's two books, 陰 Yin / 陽 Yang (SC_S/151); 反魂 -> resurrection, 厭魅 -> cursing, 練丹 -> alchemy | |
| 参番隊 | Third Unit | | Kidoushuu unit sent along the Koushuu Road | |
| 黄龍 | Kouryuu | | | |
| 両 | ryo | | currency | |
| お杏 | Okyou | | Kyouka's nickname (Misato: お杏さん -> Okyou-san) | |
| 切支丹 | Christian | | Misato's hidden faith (SC_S/22) | Kirishitan |
| 妖氣 | evil aura | | | |
| 心毒 | heart-poison | | "the dark ki that builds up in a heart"; 氣 alone -> ki (not a check term) | |
| 御屋形様 | my lord / lord / lorrrd | | D33, as the prequel: "my lord" / "our lord" (clan and retainers), vocative "My lord"; an outsider: "this 'lord' of yours"; leader of the Kidoushuu (Mikazuchi, SC_S/32) | |
| 夜魔族 | Midian | | ruby ミディアン; Vlad's vampire race (SC_S/102) | |
| 鬼兵隊 | Oni Corps | | the shogunate's trial unit (Mifuyu's?), SC_S/104 | |
| 泉岳寺 | Sengakuji | | caption "Sengakuji—Afternoon" (24 limit) | |
| 天の岩戸 | Heavenly Rock Cave | | SC_S/104 Grave Voice | |
| 金王八幡 | Konnou Hachiman | | 金王八幡神社 -> Konnou Hachiman Shrine, Kongou's shrine in Hanezawa Village (羽根沢村) on the Shibukawa (渋川), SC_S/111 | |
| 龍穴 | dragon point | | where dragon veins gather (Kongou, SC_S/111) | |
| 市子 | medium | | 市子のお七 -> Oshichi the medium; 口寄せ -> call up (the dead); 梓弓 -> azusa bow | |
| 家光 | Iemitsu | | Lord Iemitsu, 3rd shogun; mother 春日局 -> Lady Kasuga | |
| 卑弥呼 | Himiko | | of Yamatai (邪馬台国); her 鬼道 -> the Kidou; 外法箱 -> gehou box; 『皇都午睡』 -> "Kouto Gosui" (SC_S/111) | |
| 切支丹宗門奉行 | Commissioner of Christian Affairs | | Inoue Chikugo-no-kami Masashige (井上筑後守正重, historical; title kept in Japanese order); his descendant Shigehisa Inoue = Armory Magistrate (留守居具足奉行) | |
| 火盗改 | Arson and Theft Patrol | | Mikuriya's office (火附盗賊改) | |
| 旗本 | bannerman | | 旗本屋敷 caption -> "Bannerman Mansion" | hatamoto |
| 陰氣 | dark ki | | the orb's power (Tokisuza, SC_S/42); 陰 alone -> darkness | |
| 付喪神 | tsukumogami | | object spirits; 物の怪 -> mononoke, "thing-spirit"; 付喪 = 九十九 "ninety-nine" | |
| 龍樹菩薩眼 | Nagarjuna Bodhisattva Eye | | full name of the Bodhisattva Eye | |
| 忘八 | brothel master | | 忘八屋 too | |
| 仲の町 | Nakanochou | | Yoshiwara main street; caption "Nakanochou—6 p.m." | |
| 女衒 | procurer | | buys poor girls and sells them to the quarters (SC_S/41) | zegen |
| 風水 | feng shui | | Tokisuza's lecture (SC_S/51); 龍脈 -> dragon veins, 氣脈 -> ki channels | |
| 四神 | Four Gods | | 青龍 Azure Dragon (E), 朱雀 Vermilion Bird (S), 白虎 White Tiger (W), 玄武 Black Tortoise (N) | |
| 四神相応 | Four Gods Accord | | in quotes: the "Four Gods Accord" | |
| 天海 | Tenkai | | historical monk, 天海僧正 -> High Priest Tenkai (not Tenkai Kozunu 天戒) | |
| 飛水流 | Hisui School | | Suzuri's ninja line, guarded by the Black Tortoise; 苦無 -> kunai | |
| 木魂 | kodama | | tree spirit (Yuukei's tale) | |
| 大宇宙党 | Great Cosmos Squad | | the noble-thief trio in red / black / pink ninja garb (read おおぞらとう; SC_S/71); "the Great Cosmos Squad"; 義賊 -> noble thieves | |
| 送り提灯 | Following Lantern | | capitalised, the Honjo wonder (SC_S/71); Shido: ball lightning (雷球) | |
| 川開き | River Opening | | the Ookawa festival with fireworks; the shogun is to watch (SC_S/71) | |
| 弁天堂 | Bentendou | | Takeru's fireworks house in Ryougoku (Miya's father = "the master"); 《弁天》 -> "Benten" | |
| 玉屋 | Tamaya | | Edo fireworks house ("the Tamaya"; cry "Tamaya!"); 玉屋市兵衛 -> Ichibei Tamaya | |
| 鍵屋 | Kagiya | | Edo fireworks house ("the Kagiya"; cry "Kagiya!") | |
| 玉手箱 | treasure box | | Shido's "treasure box for when you're in trouble" (holds Takeru's costume) | |
| 鼠小僧 | Nezumi Kozou | | 鼠小僧次郎吉 -> Nezumi Kozou Jirokichi, the famous thief | |
| 依代 | vessel | | Tenkai's spirit is to be brought down into a "vessel" that is a "person"; 器 -> "receptacle" (not a check term: 器 is in 武器 etc.) | |
| 勾玉 | Magatama | | "the Magatama"; 陽之勾玉 / 陰之勾玉 -> Yang / Yin Magatama (SC_S/302) | |
| 呪禁師 | Jugon master | | 呪禁道 -> the Way of Jugon; 禁呪 -> forbidden curse; 《禁》 -> "Forbid!" (SC_S/291) | |
| 縮地の法 | Earth-Shrinking Art | | "a twisted form of the Earth-Shrinking Art" (SC_S/232) | |
| 大蛇の呪い | serpent's curse | | the Koishikawa legend (SC_S/31); 大蛇 -> giant serpent; 奇病 -> strange disease (not a check term) | |

## Speakers
Speaker plates (the window's first line). One English plate per JP tag; `spk:` batch rows add to this table.
| JP | EN |
|---|---|
| 京梧 | Kyougo |
| 桔梗 | Kikyou |
| 九角 | Kozunu |
| 雄慶 | Yuukei |
| 美里 | Misato |
| 風祭 | Kazamatsuri |
| 九桐 | Kudou |
| 小鈴 | Kosuzu |
| 御神槌 | Mikazuchi |
| 涼浬 | Suzuri |
| 時諏佐 | Tokisuza |
| 杏花 | Kyouka |
| 火邑 | Homura |
| ほのか | Honoka |
| 雹 | Hyou |
| 葛乃 | Katsuno |
| 真那 | Mana |
| 美冬 | Mifuyu |
| 支奴 | Shido |
| 御厨 | Mikuriya |
| 嵐王 | Ran'ou |
| 円空 | Enkuu |
| 梅月 | Baigetsu |
| 風々斎 | Fuufuusai |
| 武流 | Takeru |
| 壬生 | Mibu |
| 奈涸 | Nagare |
| 們天丸 | Montenmaru |
| 花音 | Kanon |
| クリス | Chris |
| 泰山 | Taizan |
| 比良坂 | Hirasaka |
| 弥勒 | Miroku |
| 劉 | Ryuu |
| 犬神 | Inugami |
| 十郎太 | Juurouta |
| お凛 | Orin |
| 柳生　宗祟 | Munetaka Yagyuu |
| 柳生　宗崇 | Munetaka Yagyuu |
| 柳生　十兵衛 | Juubei Yagyuu |
| 百鬼 | Nakiri |
| 京都守護職・松平容保 | Lord Katamori Matsudaira |
| 崑崙 | Konron |
| 与助 | Yosuke |
| 美弥 | Miya |
| お葉 | Oyou |
| ピセル | Pisel |
| ヴラド | Vlad |
| ヴラド伯爵 | Count Vlad |
| 真由 | Mayu |
| 蜉蝣 | Kagerou |
| 金剛 | Kongou |
| お政 | Omasa |
| 安倍　晴明 | Abe no Seimei |
| サマエル | Samael |
| ケムエル | Kemuel |
| 紅影 | Akakage |
| 黒影 | Kurokage |
| 榊 | Sakaki |
| 黒蝿翁 | Kokujou-ou |
| 黒蠅翁 | Kokujou-ou |
| 又一郎 | Mataichirou |
| 十四代将軍・徳川家茂 | Shogun Iemochi Tokugawa |
| 新撰組隊士・沖田　総司 | Shinsengumi's Souji Okita |
| 沖田　総司 | Souji Okita |
| 沖田 | Okita |
| 高野山阿闍梨・円空 | Enkuu, Kouya Abbot |
| 神夷　京士浪 | Kyoushirou Kamui |
| 軍艦奉行・勝麟太郎 | Navy Magistrate Rintarou Katsu |
| ジェフ | Jeff |
| 少年 | Boy |
| 少女 | Girl |
| 老人 | Old Man |
| 男の声 | Man's Voice |
| 女の声 | Woman's Voice |
| 少女の声 | Girl's Voice |
| 大勢の声 | Many Voices |
| 黒い{l}羽織{(}はおり{)}の男 | Man in a Black Haori |
| 黒い羽織の男 | Man in a Black Haori |
| 店の主人 | Proprietor |
| 御付きの男 | Attendant |
| 鬼面の男 | Oni-Masked Man |
| 店の親父 | Shop Owner |
| 茶屋の娘 | Teahouse Girl |
| 客の声 | Customer's Voice |
| 茶屋の娘の声 | Teahouse Girl's Voice |
| 浪人・壱 | Ronin 1 |
| 浪人・弐 | Ronin 2 |
| 店の親父の声 | Shop Owner's Voice |
| 若い男の声 | Young Man's Voice |
| 若い剣士 | Young Swordsman |
| 他の客 | Other Customers |
| 浪人・参 | Ronin 3 |
| 浪人たち | Ronin |
| 若い僧侶 | Young Monk |
| 若い僧侶の声 | Young Monk's Voice |
| 浪人 | Ronin |
| 若い男 | Young Man |
| {l}大坂城城代{(}おおさかじょうじょうだい{)}・{l}大久保{(}おおくぼ{)}{l}一翁{(}いちおう{)} | Osaka Castellan Ichiou Okubo |
| 大坂城城代・大久保一翁 | Osaka Castellan Ichiou Okubo |
| 十四代将軍・{l}徳川家茂{(}とくがわいえもち{)} | Shogun Iemochi Tokugawa |
| {l}高野山阿闍梨{(}こうやさんあじゃり{)}・{l}円空{(}えんくう{)} | Enkuu, Kouya Abbot |
| 軽そうな若い男の声 | Flippant Young Man's Voice |
| 軽そうな若い男 | Flippant Young Man |
| 十手をさした男 | Man with a Jitte |
| 蕎麦屋の親父 | Soba Shop Owner |
| 町人の声 | Townsman's Voice |
| 若い侍 | Young Samurai |
| 白い着物の女 | Woman in a White Kimono |
| {l}不精髭{(}ぶしょうひげ{)}を生やした男 | Unshaven Man |
| 不精髭を生やした男 | Unshaven Man |
| {l}野太{(}のぶと{)}い声 | Deep Voice |
| {l}大柄{(}おおがら{)}な{l}僧侶{(}そうりょ{)} | Burly Monk |
| 大柄な僧侶 | Burly Monk |
| 鬼 | Oni |
| 代理の医者 | Stand-in Doctor |
| 若い女の声 | Young Woman's Voice |
| 少年の声 | Boy's Voice |
| 別の少年の声 | Another Boy's Voice |
| 少年たち | Boys |
| 病人・壱 | Patient 1 |
| 病人・弐 | Patient 2 |
| 大蛇 | Giant Serpent |
| 京梧・雄慶 | Kyougo and Yuukei |
| {l}妖艶{(}ようえん{)}な女の声 | Alluring Woman's Voice |
| 妖艶な女 | Alluring Woman |
| 切れ長の目の女 | Almond-Eyed Woman |
| 町人の男・壱 | Townsman 1 |
| 町人の男・弐 | Townsman 2 |
| 町人の女 | Townswoman |
| 町人・壱 | Townsfolk 1 |
| 町人・弐 | Townsfolk 2 |
| 町人・参 | Townsfolk 3 |
| 陰気な男の声 | Gloomy Man's Voice |
| 怪しげな若い男 | Suspicious Young Man |
| 髪の短い若い女 | Short-Haired Young Woman |
| 手伝いの若者 | Young Helper |
| 眠っている老人 | Sleeping Old Man |
| 黒服の男 | Man in Black |
| 見張り・壱 | Guard 1 |
| 見張り・弐 | Guard 2 |
| 京梧の声 | Kyougo's Voice |
| 耳障りな声 | Grating Voice |
| 太った男 | Fat Man |
| 留守居具足奉行・井上　重久 | Armory Magistrate Shigehisa Inoue |
| {l}与助{(}よすけ{)} | Yosuke |
| 黒衣の男 | Man in Black Robes |
| {l}儚{(}はかな{)}げな遊女 | Frail Courtesan |
| 儚げな遊女 | Frail Courtesan |
| {l}文遣{(}ふみつか{)}いの若い男 | Young Letter Carrier |
| 文遣いの若い男 | Young Letter Carrier |
| 威勢のいい男の声 | Brash Man's Voice |
| 飛脚の少年 | Courier Boy |
| そばかすの少女 | Freckled Girl |
| {l}香具師{(}や　　し{)}・壱 | Peddler 1 |
| 香具師・弐 | Peddler 2 |
| 香具師・参 | Peddler 3 |
| 香具師 | Peddler |
| 面打ち師の男 | Mask Carver |
| 三味線の女 | Woman with a Shamisen |
| 三味線屋の男 | Shamisen Seller |
| 親父 | Old Man |
| 海苔屋の親父 | Nori Seller |
| 男たちの声 | Men's Voices |
| 男たち | Men |
| 高い男の声 | High-Pitched Man's Voice |
| 色白の男 | Pale Man |
| 甲高い男の声 | Shrill Man's Voice |
| 目つきの妖しい男 | Shifty-Eyed Man |
| 妖艶な女の声 | Alluring Woman's Voice |
| 妖艶な遊女 | Bewitching Courtesan |
| {l}番頭新造{(}ばんとうしんぞう{)}の女 | Courtesan's Attendant |
| 番頭新造の女 | Courtesan's Attendant |
| 気味の悪い声 | Eerie Voice |
| 鋭い女の声 | Sharp Woman's Voice |
| 目つきの鋭い女 | Sharp-Eyed Woman |
| 刀を差した女 | Woman with a Sword |
| {l}多葉粉屋{(}た　ば　こ　や{)}の親父 | Tobacconist |
| 多葉粉屋の親父 | Tobacconist |
| 女衒の男 | Procurer |
| 怨霊 | Vengeful Spirit |
| 時諏佐の声 | Tokisuza's Voice |
| 女衒の男の霊 | Procurer's Ghost |
| 与助の声 | Yosuke's Voice |
| お葉の声 | Oyou's Voice |
| 黒髪の男 | Black-Haired Man |
| {l}細身{(}ほそみ{)}の少女 | Slender Girl |
| 細身の少女 | Slender Girl |
| 涼浬の声 | Suzuri's Voice |
| {l}柄{(}がら{)}の悪い男たちの声 | Thugs' Voices |
| 柄の悪い男たちの声 | Thugs' Voices |
| 柄の悪い男の声 | Thug's Voice |
| 柄の悪い男 | Thug |
| 別の柄の悪い男 | Another Thug |
| 老人の声 | Old Man's Voice |
| 柄の悪い男たち | Thugs |
| 茶屋の女 | Teahouse Woman |
| 町人たち | Townsfolk |
| 骨董品屋の老人 | Antique Shop Old Man |
| 吟味方同心 | Inquiry Constable |
| 町奉行吟味方・森川　又兵衛 | Inquiry Officer Matabei Morikawa |
| 役人 | Official |
| 見物人たち | Onlookers |
| 忍装束の男 | Man in Ninja Garb |
| くノ一の少女・壱 | Kunoichi Girl 1 |
| くノ一の少女・弐 | Kunoichi Girl 2 |
| 門番 | Gatekeeper |
| 町人風の男 | Man Dressed as a Townsman |
| 茶屋の親父 | Teahouse Owner |
| にやけた男 | Grinning Man |
| 男の大声 | Man's Loud Voice |
| 船乗り・壱 | Sailor 1 |
| 船乗り・弐 | Sailor 2 |
| 雄慶の声 | Yuukei's Voice |
| 謎の兵 | Mysterious Soldier |
| 船乗りの声 | Sailor's Voice |
| 中年の男の声 | Middle-Aged Man's Voice |
| 役人の男 | Official |
| {l}浅黄色{(}あさぎいろ{)}の{l}羽織{(}はおり{)}の男・壱 | Man in a Pale Blue Haori 1 |
| 浅黄色の羽織の男・弐 | Man in a Pale Blue Haori 2 |
| 浅黄色の羽織の男・参 | Man in a Pale Blue Haori 3 |
| {l}色褪{(}いろあ{)}せた着物の男 | Man in a Faded Kimono |
| 野次馬の男・壱 | Onlooker 1 |
| 野次馬の男・弐 | Onlooker 2 |
| 色褪せた着物の男 | Man in a Faded Kimono |
| 新撰組の男たち | Shinsengumi Men |
| 新撰組の男・壱 | Shinsengumi Man 1 |
| 新撰組の男・弐 | Shinsengumi Man 2 |
| 涼やかな男 | Cool-Looking Man |
| 酔っ払った男の声 | Drunk Man's Voice |
| 遊女・壱 | Courtesan 1 |
| {l}隻眼{(}せきがん{)}の男 | One-Eyed Man |
| 隻眼の男 | One-Eyed Man |
| 遊女・弐 | Courtesan 2 |
| 遊女たち | Courtesans |
| 威圧的な声 | Imposing Voice |
| 羽織の男 | Man in a Haori |
| 京都守護職・松平　容保 | Lord Katamori Matsudaira |
| 岩の様な{l}体躯{(}たいく{)}の男 | Man Built Like a Boulder |
| 岩の様な体躯の男 | Man Built Like a Boulder |
| 芹沢　鴨 | Kamo Serizawa |
| 日本刀を背負った男 | Man with a Sword on His Back |
| {l}恰幅{(}かっぷく{)}のいい男 | Portly Man |
| 商人 | Merchant |
| 恰幅のいい男 | Portly Man |
| 謎の影の声 | Mysterious Shadow's Voice |
| 紅い忍び装束の男 | Man in Red Ninja Garb |
| 黒い忍び装束の男 | Man in Black Ninja Garb |
| 桃色の忍び装束の女 | Woman in Pink Ninja Garb |
| {l}威勢{(}いせい{)}のいい女の声 | Brash Woman's Voice |
| 野太い男の声 | Deep Male Voice |
| 元気な少女の声 | Cheerful Girl's Voice |
| 眼鏡をかけた少年 | Boy with Glasses |
| 若い職人風の男・壱 | Young Craftsman 1 |
| 若い職人風の男・弐 | Young Craftsman 2 |
| 若い職人風の男・参 | Young Craftsman 3 |
| 若い職人風の男たち | Young Craftsmen |
| 粗末な着物の少女 | Girl in a Shabby Kimono |
| 商人風の男 | Merchant-Looking Man |
| 商売人風の男 | Merchant-Looking Man |
| 客の男・壱 | Customer 1 |
| 客の男・弐 | Customer 2 |
| 威勢のいい少年の声 | Brash Boy's Voice |
| 粗野な男の声 | Rough Man's Voice |
| 気丈そうな少女 | Strong-Willed Girl |
| 若い職人風の男 | Young Craftsman |
| 花火師・壱 | Fireworks Maker 1 |
| 花火師・弐 | Fireworks Maker 2 |
| 花火師・参 | Fireworks Maker 3 |
| 弁天堂の親方 | Bentendou's Master |
| 美弥の声 | Miya's Voice |
| 聞き覚えのある声 | Familiar Voice |
| 花火職人の若者・壱 | Young Fireworks Maker 1 |
| 花火職人の若者・弐 | Young Fireworks Maker 2 |
| 花火職人の若者・参 | Young Fireworks Maker 3 |
| 桃影 | Momokage |
| 紅影・黒影・桃影 | Akakage, Kurokage & Momokage |
| 花火師の若者・壱 | Young Fireworks Maker 1 |
| 花火師の若者・参 | Young Fireworks Maker 3 |
| 浪人・四 | Ronin 4 |
| 花火職人の若者たち | Young Fireworks Makers |
| 陰気な声 | Gloomy Voice |
| 臥龍館門下生・壱 | Garyuukan Disciple 1 |
| 臥龍館門下生・弐 | Garyuukan Disciple 2 |
| 臥龍館門下生・参 | Garyuukan Disciple 3 |
| 臥龍館門下生・四 | Garyuukan Disciple 4 |
| 門下生たち | Disciples |
| 侍 | Samurai |
| 人形に乗った女 | Woman Riding a Puppet |
| 鬼面の男・壱 | Oni-Masked Man 1 |
| 鬼面の男・弐 | Oni-Masked Man 2 |
| 鬼面の男たち | Oni-Masked Men |
| 鬼面の剣士 | Oni-Masked Swordsman |
| 怪しげな男 | Shady Man |
| 見世物屋主人 | Freak Show Owner |
| 頭に響く女の声 | Woman's Voice in His Head |
| 金髪の少女 | Golden-Haired Girl |
| 御厨の声 | Mikuriya's Voice |
| 観衆 | Crowd |
| 観客たち | Spectators |
| 声 | Voice |
| 幕臣の声 | Retainer's Voice |
| 幕臣 | Shogunate Retainer |
| 幕臣たち | Shogunate Retainers |
| ガンリュウ | Ganryuu |
| 魚屋 | Fishmonger |
| 豪快な女の声 | Bold Woman's Voice |
| 豪快な女 | Bold Woman |
| 若き俳諧師 | Young Haiku Poet |
| 女たち | Women |
| 獣のうなり声 | Beast's Growl |
| 謎の声 | Mysterious Voice |
| 百姓たち | Farmers |
| 百姓？ | Farmer? |
| 偽百姓 | Fake Farmer |
| {l}神夷{(}かむい{)}　{l}京士浪{(}きょうしろう{)} | Kyoushirou Kamui |
| 道着姿の少年 | Boy in Training Garb |
| 河原の無宿人たち | Riverbank Drifters |
| 病弱な少女 | Sickly Girl |
| 獣のような声 | Beastly Voice |
| 獣のような男 | Beastly Man |
| 町娘 | Town Girl |
| 町人 | Townsman |
| 少年らしい声 | Boyish Voice |
| 真那の声 | Mana's Voice |
| 下忍 | Genin |
| 清楚な少女 | Demure Girl |
| もう一人の少女の声 | Other Girl's Voice |
| 黄金の髪の青年 | Golden-Haired Young Man |
| 異国の紳士 | Foreign Gentleman |
| ほのかの声 | Honoka's Voice |
| 長屋の子供 | Row House Child |
| 長屋のおばさん | Row House Woman |
| 義手の男 | Man with an Artificial Arm |
| {l}火邑{(}ほむら{)} | Homura |
| くぐもった男の声 | Muffled Man's Voice |
| 鳥面の男 | Bird-Masked Man |
| 火邑の声 | Homura's Voice |
| 重々しい声 | Grave Voice |
| {l}市女笠{(}いちめがさ{)}を{l}被{(}かぶ{)}った女 | Woman in a Broad Hat |
| 市女笠を被った女 | Woman in a Broad Hat |
| 大柄な老人 | Large Old Man |
| 藍 | Aoi |
| 太い女の声 | Husky Woman's Voice |
| 威勢のいい女の声 | Brash Woman's Voice |
| 老女 | Old Woman |
| 男の声・壱 | Man's Voice 1 |
| 男の声・弐 | Man's Voice 2 |
| 道着姿の男・壱 | Man in Training Garb 1 |
| 道着姿の男・弐 | Man in Training Garb 2 |
| 臥龍館門下生たち | Garyuukan Disciples |
| 紅蓮の髪の男 | Crimson-Haired Man |
| 天海 | Tenkai |
| ピュセル | Pucelle |
| 不気味な声 | Eerie Voice |
| 火附盗賊改長官 | Arson and Theft Patrol Chief |
| 美里の声 | Misato's Voice |
| 火盗改同心 | Arson and Theft Patrol Constable |
| 岡っ引 | Okappiki |
| 威圧的な男の声 | Imposing Man's Voice |
| {l}牢番{(}ろうばん{)} | Jailer |
| 牢番 | Jailer |
| 甲高い声 | Shrill Voice |
| 番衆たち | Guards |
| 御厨たち | Mikuriya and the Others |
| 火盗改方同心の声 | Patrol Constable's Voice |
| 番衆・壱 | Guard 1 |
| 番衆・弐 | Guard 2 |
| 火盗改方同心 | Arson and Theft Patrol Constable |
| 火盗改たちの声 | Patrol Officers' Voices |
| 火盗改の声 | Patrol Officer's Voice |
| 鬼兵隊 | Oni Corps |
| 火盗改たち | Patrol Officers |
| 軍艦奉行・勝{l}麟太郎{(}りんたろう{)} | Navy Magistrate Rintarou Katsu |
| {l}漆黒{(}しっこく{)}の影 | Jet-Black Shadow |
| 漆黒の影 | Jet-Black Shadow |
| 猿を連れた少年 | Boy with a Monkey |
| 小猿 | Little Monkey |
| 杏花の声 | Kyouka's Voice |
| 円空の声 | Enkuu's Voice |
| 猿の声 | Monkey's Voice |
| 童В | Tanki |
| 黒蝿翁の影 | Kokujou-ou's Shadow |
| {l}威圧的{(}いあつてき{)}な男の声 | Imposing Man's Voice |
| {l}紅蓮{(}ぐれん{)}の髪の男 | Crimson-Haired Man |
| {l}馬上{(}ばじょう{)}の男 | Man on Horseback |
| 馬上の男 | Man on Horseback |
| {l}初老{(}しょろう{)}の男 | Aging Man |
| {l}家臣{(}かしん{)}の声 | Retainer's Voice |
| 家臣 | Retainer |
| 初老の男 | Aging Man |
| {l}鳥面{(}ちょうめん{)}の男 | Bird-Masked Man |
| {l}朱{(}しゅ{)}の着物の若い女 | Young Woman in a Red Kimono |
| 朱の着物の若い女 | Young Woman in a Red Kimono |
| 寝転がっている{l}僧侶{(}そうりょ{)} | Monk Lying Down |
| 寝転がっている僧侶 | Monk Lying Down |
| 獣のような{l}哭{(}な{)}き声 | Beastly Howl |
| {l}妖{(}あや{)}しく光る眼 | Eerily Glowing Eyes |
| 妖しく光る眼 | Eerily Glowing Eyes |
| 桔梗の声 | Kikyou's Voice |
| {l}大柄{(}おおがら{)}な僧侶 | Burly Monk |
| {l}門番{(}もんばん{)}の声 | Gatekeeper's Voice |
| 門番の声 | Gatekeeper's Voice |
| 村人・壱 | Villager 1 |
| 村人・弐 | Villager 2 |
| 村人・参 | Villager 3 |
| 村人・四 | Villager 4 |
| 村人の男たち | Village Men |
| 九角の声 | Kozunu's Voice |
| 見張りの声 | Lookout's Voice |
| 忍び装束の若者 | Young Man in Ninja Garb |
| 風祭の声 | Kazamatsuri's Voice |
| 村人 | Villager |
| 馬上にいた男 | Man on Horseback |
| 村人・伍 | Villager 5 |
| 風祭の腹の虫 | Kazamatsuri's Stomach |
| 村の女 | Village Woman |
| 静かな男の声 | Quiet Man's Voice |
| 十字架を下げた女 | Woman with a Cross |
| 十字架を下げた男 | Man with a Cross |
| 香具師の男・壱 | Peddler 1 |
| 香具師の男・弐 | Peddler 2 |
| 香具師の男・参 | Peddler 3 |
| 香具師の男たち | Peddlers |
| 神主 | Shrine Priest |
| 町人の女・壱 | Townswoman 1 |
| 町人の男・参 | Townsman 3 |
| 町人の女・四 | Townswoman 4 |
| 町人の男・伍 | Townsman 5 |
| 人相の悪い武士・壱 | Mean-Looking Samurai 1 |
| 人相の悪い武士・弐 | Mean-Looking Samurai 2 |
| 眼光鋭い女 | Sharp-Eyed Woman |
| 若い僧 | Young Monk |
| 臥龍館門下生 | Garyuukan Disciple |
| {l}御神槌{(}みかづち{)} | Mikazuchi |
| 御神槌の声 | Mikazuchi's Voice |
| 村人たち | Villagers |
| 村の少年 | Village Boy |
| 鬼道衆 | Kidoushuu |
| 療養所の助手 | Clinic Assistant |
| 浪人風の男たち | Ronin-Like Men |
| 浪人風の男・壱 | Ronin-Like Man 1 |
| 浪人風の男・弐 | Ronin-Like Man 2 |
| 浪人風の男・参 | Ronin-Like Man 3 |
| 侍・壱 | Samurai 1 |
| 侍・弐 | Samurai 2 |
| 侍・参 | Samurai 3 |
| 怪しい笑い声 | Eerie Laughter |
| 蛇柄目玉男 | Snakeskin Eyeball Man |
| 見世物小屋の親父の声 | Freak Show Owner's Voice |
| 派手な羽織の侍 | Samurai in a Flashy Haori |
| 侍たち | Samurai |
| 茶屋の主人 | Teahouse Proprietor |
| 花魁 | Oiran |
| 遊女 | Courtesan |
| 隻腕の男 | One-Armed Man |
| 番頭 | Head Clerk |
| 女の悲鳴 | Woman's Scream |
| 骨董品屋の主人 | Antique Shop Owner |
| 鍛冶屋 | Blacksmith |
| 役人・壱 | Official 1 |
| 役人・弐 | Official 2 |
| 下忍たち | Genin |
| 甲高い雄叫び | Shrill Howl |
| 忍装束の大猿 | Great Ape in Ninja Garb |
| 服部　半蔵 | Hanzou Hattori |
| 長い髪の少女 | Long-Haired Girl |
| 役人たち | Officials |
| 里長 | Village Elder |
| 如月家当主 | Head of the Kisaragi House |
| 桔梗・九桐・風祭 | Kikyou, Kudou & Kazamatsuri |
| {l}飄々{(}ひょうひょう{)}とした男の声 | Easygoing Man's Voice |
| 飄々とした男の声 | Easygoing Man's Voice |
| 行商人風の男 | Peddler-Looking Man |
| 上空から聞こえる声 | Voice from the Sky |
| {l}鴉天狗{(}からすてんぐ{)}・壱 | Crow Tengu 1 |
| 鴉天狗・弐 | Crow Tengu 2 |
| 鴉天狗たち | Crow Tengu |
| {l}浅黄色{(}あさぎいろ{)}の{l}羽織{(}はおり{)}の男・弐 | Man in a Pale Blue Haori 2 |
| 地の底から響く声 | Voice from Deep Below |
| 浪士風の男 | Ronin-Like Man |
| 涼やかな男の声 | Cool-Looking Man's Voice |
| 客の男 | Customer |
| 軽そうな男 | Flippant Man |
| 威勢のいい声 | Brash Voice |
| 手伝いの娘 | Helper Girl |
| 手荒そうな医師 | Rough-Looking Doctor |
| 男・壱 | Man 1 |
| 男・弐 | Man 2 |
| 前掛け姿の娘 | Girl in an Apron |
| 子供 | Child |
| 父親 | Father |
| 十手を持った男 | Man with a Jitte |
| 岡っ引の男 | Okappiki Man |
| 町同心 | Town Constable |
| 子供たちの声 | Children's Voices |
| 見張りの下忍・壱 | Lookout Genin 1 |
| 見張りの下忍・弐 | Lookout Genin 2 |
| 下忍の声 | Genin's Voice |
| 下忍・壱 | Genin 1 |
| 九桐の声 | Kudou's Voice |
| 獣のような哭き声 | Beastlike Wail |
| 傷ついた若い下忍 | Wounded Young Genin |
| 他の下忍 | Another Genin |
| 下忍・弐 | Genin 2 |
| 無表情な少女 | Expressionless Girl |
| 嵐王の声 | Ran'ou's Voice |
| 下忍・弍 | Genin 2 |
| 雹の声 | Hyou's Voice |
| {l}厳{(}いか{)}めしい男 | Stern-Looking Man |
| 厳めしい男 | Stern-Looking Man |
| 幕臣の声・壱 | Retainer's Voice 1 |
| 幕臣の声・弐 | Retainer's Voice 2 |
| 幕臣の声・参 | Retainer's Voice 3 |
| 幕臣・壱 | Shogunate Retainer 1 |
| 幕臣・弐 | Shogunate Retainer 2 |
| 幕臣・参 | Shogunate Retainer 3 |
| 幕臣・四 | Shogunate Retainer 4 |
| 幕臣・伍 | Shogunate Retainer 5 |
| 幕臣・六 | Shogunate Retainer 6 |
| 力強い女の声 | Strong Woman's Voice |
| 大柄な女 | Big Woman |
| 狼 | Wolf |
| 大きな声 | Loud Voice |
| 異形のもの | Misshapen Thing |
| {l}沖田{(}おきた{)}　{l}総司{(}そうじ{)} | Souji Okita |
| 怯えた男の声 | Frightened Man's Voice |
| 異装の男 | Oddly Dressed Man |
| メイド・壱 | Maid 1 |
| メイド・弐 | Maid 2 |
| メイドたち | Maids |
| 村の男 | Village Man |
| 黄金の髪の女 | Golden-Haired Woman |
| 偉丈夫の農夫 | Strapping Farmer |
| 夜魔族の男 | Midian Man |
| {l}異端審問官{(}いたんしんもんかん{)}・壱 | Inquisitor 1 |
| 異端審問官・壱 | Inquisitor 1 |
| 異端審問官・弐 | Inquisitor 2 |
| 夜魔族の女 | Midian Woman |
| 初老の執事 | Elderly Butler |
| 青年の声 | Young Man's Voice |
| ジェフの声 | Jeff's Voice |
| 銃兵たち | Riflemen |
| クリスの声 | Chris's Voice |
| ヴラドの声 | Vlad's Voice |
| 鈴ヶ森の大怨霊 | Great Vengeful Spirit |
| 柔和な老人 | Gentle Old Man |
| 鬼道衆下忍 | Kidoushuu Genin |
| 又一郎・お政 | Mataichirou and Omasa |
| 鈴の{l}音{(}ね{)}のような女の声 | Bell-Like Voice |
| {l}下卑{(}げ　ひ{)}た男の声 | Vulgar Man's Voice |
| お政の悲鳴 | Omasa's Scream |
| 下卑た男の声 | Vulgar Man's Voice |
| 呉服問屋・{l}備前屋{(}びぜんや{)}　{l}彦三郎{(}ひこざぶろう{)} | Draper Hikosaburo of Bizenya |
| {l}勘定奉行勝手方{(}かんじょうぶぎょうかってがた{)}・{l}倉前{(}くらまえ{)}　{l}佐衛門{(}さえもん{)} | Finance Magistrate Saemon Kuramae |
| 勘定奉行勝手方・倉前　佐衛門 | Finance Magistrate Saemon Kuramae |
| 呉服問屋・備前屋　彦三郎 | Draper Hikosaburo of Bizenya |
| お政の声 | Omasa's Voice |
| {l}端正{(}たんせい{)}な{l}顔立{(}かおだ{)}ちの少年 | Fine-Featured Boy |
| 端正な顔立ちの少年 | Fine-Featured Boy |
| 半妖の狐 | Half-Youkai Fox |
| 紅い髪の少年 | Red-Haired Boy |
| 九桐少年の声 | Young Kudou's Voice |
| {l}比良坂{(}ひらさか{)} | Hirasaka |
| {l}威丈高{(}いたけだか{)}な声 | Overbearing Voice |
| 馬上の侍 | Mounted Samurai |
| 馬から落ちている侍 | Unhorsed Samurai |
| 遠き日の天戒 | Tenkai, Long Ago |
| 遠き日の桔梗 | Kikyou, Long Ago |
| しわがれた女の声 | Hoarse Woman's Voice |
| 肉感的な女 | Voluptuous Woman |
| {l}蜉蝣{(}かげろう{)} | Kagerou |
| {l}柳生{(}やぎゅう{)}　{l}宗祟{(}むねたか{)} | Munetaka Yagyuu |
| 気の強そうな女の声 | Spirited Woman's Voice |
| 静かな声 | Quiet Voice |
| 男の叫び声 | Man's Scream |
| 風流人らしき男・壱 | Man of Taste 1 |
| 風流人らしき男・弐 | Man of Taste 2 |
| 細い男の声 | Thin Man's Voice |
| 優男 | Dandy |
| 平野凡堂 | Bondou Hirano |
| 叫び声 | Scream |
| 女の影 | Woman's Shadow |
| 香具師の男 | Peddler |
| 仲間の香具師 | Fellow Peddler |
| 妙齢の女 | Comely Woman |
| 女性の声 | Woman's Voice |
| 宮本　武蔵 | Musashi Miyamoto |
| 浪人風の男 | Ronin-Looking Man |
| 番衆 | Guardsman |
| 浪人の声 | Ronin's Voice |
| 番衆の声 | Guardsman's Voice |
| 大柄な番衆 | Burly Guardsman |
| 小鈴の声 | Kosuzu's Voice |
| 百鬼の声 | Nakiri's Voice |
| 怪しい声 | Eerie Voice |
| 真由の声 | Mayu's Voice |
| 京梧の寝言 | Kyougo Talking in His Sleep |
| 京梧の寝息 | Kyougo's Snoring |
| 若武者 | Young Warrior |
| 武将 | Warlord |

| 低い声の男 | Low-Voiced Man |
| 女の子の声 | Little Girl's Voice |
| 元気な声 | Cheerful Voice |
| 蜉蝣の声 | Kagerou's Voice |
| 男の低い声 | Man's Low Voice |
| 行商の男・壱 | Peddler 1 |
| 行商の男・弐 | Peddler 2 |
| 傷ついた男 | Wounded Man |
| 獣の声 | Beast's Voice |
| 熊 | Bear |
| 武流の声 | Takeru's Voice |
| 柳生　宗崇の声 | Munetaka Yagyuu's Voice |
| 振り袖の少女 | Girl in a Furisode |
| 十郎太の声 | Juurouta's Voice |
| 気弱な声 | Timid Voice |
| 少年剣士・宗一 | Young Swordsman Souichi |
| 少年剣士・三也 | Young Swordsman Mitsuya |
| 美冬の声 | Mifuyu's Voice |
| 花火職人・壱 | Fireworks Maker 1 |
| 花火職人・弐 | Fireworks Maker 2 |
| お凛の声 | Orin's Voice |
| 犬神の声 | Inugami's Voice |
| 女 | Woman |
| 野次馬の男 | Onlooker |
| 野次馬の女 | Woman Onlooker |
| 町の男 | Townsman |
| 町の女 | Townswoman |
| 聞き覚えのある笑い声 | Familiar Laughter |
| 支奴の声 | Shido's Voice |
| 子供の声 | Child's Voice |
| 軽快な声 | Cheerful Voice |
| 花音の声 | Kanon's Voice |
| 屋台の主人 | Stall Proprietor |
| 葛乃の声 | Katsuno's Voice |
| 猫の声 | Cat's Voice |
| 店の娘 | Shop Girl |
| 子供たち | Children |
| 店員 | Server |

