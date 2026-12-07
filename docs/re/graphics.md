# Graphics text survey

Method: static sweep of every TIM in the data files (`tools/gfx_sweep.py` -> `work/gfx/sweep/` 95 sheets and
`work/gfx/bulk/` for BGPIC/CHR/EFCEAT/SK_PIC), each sheet reviewed read-only by `codex exec`
(`tools/gfx_review.py`; raw verdicts `work/gfx/review*/`, legible hits `work/gfx/review_hits.tsv`). The marker-build
tour (phase 5/8) adds anything drawn another way. TIM # = index in the file's sweep (`work/gfx/sweep/index.tsv`).
All data files are the same on all three discs: one edit, written to every disc.

Plan legend: **redraw** = English art (D5); **text** = drawn at runtime from a font, handled as text;
**keep** = not translated (reason given).

## Progress (session bc; pipeline `tools/gfx.py`, brief `docs/graphics-brief.md`, row lists `work/gfx/<group>.txt`)

Drawn (offline checks: `gfx.encode`, `gfx.outside` 0), regenerate with `tools/gfx_<group>.py`: banners (pilot,
`gfx.py render banners`), cards (CARD.MFP 0-229), episodes (GRP 0-65, SAVELOAD 67-68), efceat_titles, efceat_misc,
bgpic (+ CHR 0/353, EFCEAT 552), menus (DISC, OPENING, DETAILS, HENSEI, NAME, CHNAME7, Y_BG, HOLYLAND, SIKI 4/20,
SIM_PACK, ADVSYS 7-14), signs (KEEP 1-16, BGSCR 39/40/50-52). 489 images in the build.
Seen in game: banners (b000 enemy turn), battle cards + save cards (`work/qa/g1/pick.png`).
**Not done:** news (NEWS_D 0-183, NEWS 0-7, ITEM_SP 0-22: rotated newspaper pages in 240x256 tiles; stitch,
translate, re-tile), haiku fragments (EFCEAT 337-372), EFCEAT 522-546/548-550 caption stills (unreadable at size:
check in game), the three source-TODO rows at the end, the 第N戦 battle label (not in EFCEAT: find source).
Agent notes to verify in game: KEEP 5 read as "Shop" (illegible), KEEP 13/14/15 readings, SIM_PACK label meanings
(禁 BAN, 熱戦 Duel, 見切り Evade, マス Tiles), DETAILS 12 / HENSEI 7 order card 強制 drawn "MOVE", EFCEAT 547 speaker
(read 【竜】), EFCEAT 172/176 number piece cleared, ADVSYS orbs are TIM 7-14 (survey said 6-13).

## Rows

| Screen / use | File | TIM # | Content | Plan |
|---|---|---|---|---|
| ADV emotion input (感情入力) | `DATS/ADV/ADVSYS.MFP` | 6-13 (24×24 4bpp orbs) | 愛 悩 喜 友 同 悲 冷 怒 | redrawn as icons (D36) |
| ADV button hints | `DATS/ADV/ADVSYS.MFP` | 17, 19 | L1 R1 L2 R2 (Latin) | keep |
| Battle intro cards | `DATS/SLG/CARD.MFP` | 0-229 (110×180 8bpp, vertical) | pairs: `勝利条件 全ての敵を斃せ` + location (`龍泉寺地下`…), one pair per battle | redraw (largest job: ~115 location cards + victory-condition variants; typeset from `BATTLE.MFP` strings) |
| Episode cards (save/load, episode start) | `DATS/MEM/GRP.MFP` | 0-65 (100×208 8bpp) | `第N話` + title with furigana (`妖變`, `白蛇抄`, `付喪`, `刺客`, `夜祭`, `蛍`…) over character art | redraw (episode number + English title over the art) |
| Save/load cards | `DATS/MEM/SAVELOAD.MFP` | 67, 68 | `無題` (untitled), `不可` (unavailable) | redraw |
| Disc swap screens | `DATS/SYSTEM/DISC.MFP` | 1, 2 (320×240) | `陰之章を入れて下さい【DISC 2へ】`, `邪之章を入れて下さい【DISC 3へ】` | redraw |
| Opening (prologue) calligraphy | `DATY/FIVE_BG/OPENING.MFP` | 0-8 (96×192) | 太極 妖變 宿星 外法 鬼道 龍脈 式神 菩薩 眼 | redraw (keyword cards) |
| New Game intro card | `DATY/FIVE_BG/OPENING.MFP` | 10 (320×224, red + ruby) | 遠き動乱の世――後に、《幕末》と呼ばれる時代 (9 = © line, kept) | redrawn (`gfx_bgpic.py` NARR); found 2026-12-06 |
| Battle turn banners | `DAT/TIM/MIKATA.TIM`, `TEKI.TIM`, `SYOUBU.TIM` | 0 | 味方行動, 敵行動, 勝負 (brush calligraphy) | redraw |
| Battle legend | `DAT/TIM/SIM_PACK.TIM` | 0 | small labels (`禁`, `マス`…) | redraw (zoom check in tour) |
| Demo banner | `DAT/TIM/GAMESHOW.TIM` | 0 | `2001年 夏 発売予定 乞うご期待!!` | keep (unused trade-show leftover; check it never shows) |
| Party / form screens | `DATY/FIVE_BG/DETAILS.MFP` 6, 12, 15; `HENSEI.MFP` 7-9 | | `寄り道設定 編成読込 戦場確認 あらすじ 分岐選択`, `出陣`, `出陣・移動・待機`, `剣戟之間` | redraw |
| Character name plates | `DATY/FIVE_BG/NAME.MFP` 0-1, `CHNAME7.MFP` 1 | | `蓬莱寺 京梧`, `美里 藍` with readings | redraw (Kyogo Horaiji, Ai Misato) |
| Battle background emblem | `DATY/FIVE_BG/BACK_BG.MFP` | 1 | 魂 | redraw or keep as emblem (decide in tour) |
| Shop / extra-area titles | `DATY/SHOP/Y_BG.MFP` 38-41, 53; `HOLYLAND.MFP` 0-3 | | `剣戟之間`, `龍泉寺地下`, `鬼岩窟`, `崑崙山`, `闘将!! 拉麺洞` | redraw |
| Newspapers (瓦版) | `DATY/SHOP/NEWS_D.MFP` 184, `NEWS.MFP` 8, `ITEM_SP.MFP` 0-21 (240×256 4bpp, rotated) | | full articles, mastheads | redraw (big job; read them full-size in phase 8 first) |
| Shikigami / compose screen | `DATY/COMP/SIKI.MFP` 4, 15, 20; `EXPERI.MFP` 0 | | `木 火 土 金 水 無`, `霊符`, `呪 念 符 札`, occult diagram | redraw elements labels; diagram keep (decorative) |
| Charm item icons | `DATY/ITEM/ITEM.MFP` | 150-153 | `御守` | keep (tiny icon lettering, read as decoration) |
| Talk-map location signs | `DATS/TALK/KEEP.MFP` | 1-16 | `吉原 病院 道場 茶屋 見世物小屋 耶蘇教会 桔梗…` | redraw (they label map destinations) |
| Route maps | `DATS/ADV/BGSCR.MFP` | 39, 40 | Koshu-kaido station names (小仏峠 上鳥沢 … 大月 …) | redraw (map labels) |
| School gate sign | `DATS/ADV/BGSCR.MFP` | 50-52 | 真神 學舎 | redraw if legible at 1× (tour) |
| Scenery signs | `DATS/ADV/BGCRS.MFP` 81-86, 108-109, 120-164 | | `御休處`, `おだんご 名物`, illegible shop signs | keep (scenery, mostly illegible at game resolution) |
| Studio logo | `DATS/SYSTEM/LOGO.MFP` | 2 | 崑崙 魔人プロジェクト | keep (company logo, D5) |
| Title logo | title screen (source to find in tour) | | 東京魔人學園外法帖 | keep (no official English logo, D5) |
| Font sheets (not graphics text) | `DATS/SYSTEM/EXTFONT.MFP` 0-39, `EXTRUBY.MFP` 1-2 | | kana / kanji / unit glyph sheets | text: a TIM font, part of the phase 5 font work |

Title menu `始めから`/`続きから` is font text in `DATY/OV/OV_OP.BIN`, not graphics (`text.md`).

## Not covered by the static sweep (check in the marker tour)

- Files with images in another format (no TIM found): `DAT/MAP/MAP.MFP`, `DAT/ANIMA/C_ANIM.MFP`, `OBJ_ANIM.MFP`,
  `DATY/ANIMA/HEN_ANIM.MFP`, `DATS/EFFECT/EFCSIKI.MFP`, `DATY/SHOP/BARTER.MFP`, `SHOP.MFP`.
- FMV `GEHOU_*.STR` (opening/ending): check for burned-in text in phase 8.
- Portraits `DATS/ADV/CHR.MFP` were sampled (3 of 20 sheets), the rest assumed text-free: confirm in the tour.

## Bulk files (`work/gfx/bulk/`, verdicts `work/gfx/review_bulk/`, legible list `work/gfx/bulk_small.txt`)

| Screen / use | File | TIM # | Content | Plan |
|---|---|---|---|---|
| Episode title cards (full screen) | `DATS/EFFECT/EFCEAT.MFP` | 172, 176, 387-461 | `第N話 <title> <reading>` for every episode of both routes, `外伝壱話/弐話`, `最終話 眞神` | redraw (one per episode: number + English title) |
| Battle command menu | `EFCEAT.MFP` | 464, 465 | `味方のターンを終了しますか？ はい いいえ`, `移動 技 道具 装備 待機 次へ 終了` | redraw (high priority: every battle) |
| Help / status labels | `EFCEAT.MFP` | 397-401 | `水属性…`, `レベル 式神弱点 経験値 攻撃力 防御力`, `技番号 五行属性 技型 技レベル 効果名`, `状態不能 支援回復 種別`, `方向キー ○ボタン ×ボタン □ボタン` | redraw |
| Haiku phrases (句詠み minigame) | `EFCEAT.MFP` | 337-372 | 5/7-syllable fragments (`月はやし`, `春の夢`, `他生の縁`…) | redraw (needs a translation pass that keeps the fragments combinable) |
| Title logo, end message | `EFCEAT.MFP` | 463, 521 | `東京魔人學園外法帖`; `長い時間 外法帖を 遊んで頂き ありがとう…` | logo keep (D5); message redraw |
| Misc. effect text | `EFCEAT.MFP` | 183-186, 373-374, 377, 402, 404, 470, 547, 551 | `目醒めよ―`, `大盗`, `第弐戦`, `【杏】おやすみなさい…`, `闇が誘う…` | redraw |
| Skill-effect calligraphy | `EFCEAT.MFP` | 3, 44-51, 82-108, 175, 202, 218, 234, 237, 334 | 臨兵闘者皆陣列在前, single-kanji bursts (鋼 刃 斬…), 仁義礼智, 色即是空, `絶妙剣 一閃` | redraw the phrases that read as captions (`絶妙剣 一閃`, `勇気 友情 愛`); keep single-kanji bursts and mantras as decorative (decide in the tour, log in decisions.md) |
| Story time cards | `DATS/ADV/BGPIC.MFP` | 237-245, 375, 376, 518, 703, 750, 769, 790, 802, 838, 859-862, 33 | `慶応二年（一八六六年）春`, `半年後`, `翌日`, `三月後`, `三日後`, dated report cards (`六月五日、暁七ツ刻…`), ending narration (`《大政奉還》と呼ばれる…`) | redraw |
| Narration screens | `BGPIC.MFP` | 40-53 | `風水―― 中国古来より伝わる地相占術。…` (prologue text over art) | redraw |
| `To be continued`, prompts | `BGPIC.MFP` 279, 617; `CHR.MFP` 0, 353 | | `つづく`, `目醒めよ―`, `第壱話 縁`, `完` | redraw |
| Background route map | `BGPIC.MFP` | 636 | `小仏・駒木野・高尾山・横山・日野・府中…` | redraw (map labels) |
| Background signs | `BGPIC.MFP` | 8, 158-159, 178, 194, 253, 255, 283-291, 320, 405, 418, 433-434, 556, 628, 779, 812, 856 | `花火師`, `泉岳寺`, `寺田屋`, `酒問屋 伏見屋`, `誠` banner, `真神學舎`… | keep (scenery; legible landmark names get a caption only if the script doesn't name them) |
| Skill cutscene card | `DATY/COMP/SK_PIC.MFP` | 552 | `【嵐王】あの男が、希望を連れて来たか` | redraw |
| Schedule / equip button help (found 2026-11-28; source found 2026-11-30: a 12x12 glyph grid in the 252x247 TIM, x 144-251, rows y 191 `決定入力??詳細`, 203 `戻る実行前へ次へ`, 215 `装備解除出陣選択`; hensei draws single cells 解 詳 装 出 + one 2-cell word at x 192 y 191 as 12x12 FT4s, tpage 0x15 clut 0x7cd6, `work/qa/henseiram`) | `DATY/FIVE_BG/DETAILS.MFP`, `HENSEI.MFP` | 0 | `○装備 □詳細 ×戻る`, `○実行 □詳細 △装備 ×戻る R1交換` (`work/qa/regen/sched_r1/warp.png`) | redraw |
| Sword-grade badges in the equip list (found 2026-11-28; source 2026-11-30: `DATY/FIVE_BG/DETAILS.MFP` entry 5 = `HENSEI.MFP` entry 2, one 252x34 4bpp TIM, 32 CLUTs; row y~10-22, x~84-203 = 15 cells ~8 px: 新_物 上手物 業_物 大業物 神代物 (3 cells per grade), then 逆天地王 in another CLUT; VRAM (277,476) in eq_test) | DETAILS 5 / HENSEI 2 | 4bpp | `新`, `物` beside item names (`docs/boxes/equip_list.png`) | redraw |
| Side-trip signboards (found 2026-11-30) | `DATY/SHOP/YORI_1.MFP` 0, `YORI_2.MFP` 0 | 8bpp | 如月骨董品店 瓦版屋 霊場 / 式神創成 (red brush, kana readings beside) | redrawn turned 90 degrees (`gfx_menus.BOARDS`, D28) |
| Next-episode map (found 2026-11-30) | `DATS/ADV/BGPIC.MFP` | 30 | period map of Edo Bay: 浦賀 (red plate), 江戸城, many tiny place names | the two big labels redrawn (`gfx_menus.edo_map`); tiny names kept as map art |
| Battle turn-order numerals (found 2026-11-28, source TODO) | ? | ? | `壱 弐 参 … 拾壱 拾弐` column on the right of the map (`docs/boxes/battle_unit.png`) | redraw or keep |
