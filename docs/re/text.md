# Text engine

Encoding everywhere: **Shift-JIS (cp932)**, fullwidth only (no halfwidth kana, no ASCII inside dialogue). Verified:
decoded scenes read as dialogue; every char of real text is in the game font `DATS/ADV/FONT1.FPK`/`FONT2.FPK`
(that membership test is how `tools/textscan.py` separates text from image noise). No compression anywhere.

## Prior work

No English (or other) fan translation of the PS1 game found (web search 2026-11-15). Nothing to build on.

## Scenario scripts `DATS/ADV/SC_{S,I,Y}.MFP` (`tools/scene.py`)

Outer MFP flag 0x85, entry id = scene number. SC_S 99 scenes (ids 11-333; main story, ~1.4M chars), SC_I 88 (ids
1610-2928), SC_Y 90 (ids 311-2928); 14,827 segments in all. Each scene is a flag-1 MFP with 6 entries:

| # | content |
|---|---|
| 0 | u16 table (guess: flags / label ids; `[0]` equals the segment count in some scenes only), then records incl. **choice menus** (verified in game 2026-11-30, `tools/choices.py`, `script/choices.json`, 1439 options): `<p> <c> u16` + p prefix bytes + slots of 34 bytes (SJIS + NUL pad), c = 0x22 two options, 0x33 three (0x23/24/25: fewer filled). Written in place; their glyphs join the scene subset |
| 0 (flow, read 2026-12-06 from the script, not traced in code) | u16 count n, then n u16 offsets (×4): one block per segment k = what runs after segment k. Byte 1 = kind. `00 00 tt 00`: goto tt. `00 22`/`00 33` menu: u16 id, 2/3 option slots, per option u16 count + affection lists, then per option `xx 08 tt 00 00 00` (target tt). Type 1 / 3 = emotion input: u16 no-input target, 8 affection lists (`[char][n]` + n u16 = delta·32 + attr), then 8 u16 targets in orb order Love Worry Joy Pal Pity Sad Cold Anger. `00 0n` conditional: u16 default, n records `20 18 char 999 threshold tt` (affection ≥ threshold, first match wins; `20 28 flag tt` = flag set). Party ids: 0 Kyougo, 1 Misato, 2 Daigo, 3 Kosuzu. `02 00 tt flag` / `05 00 tt f1 f2`: goto tt, apparently setting the flag(s) (recruit flags: 807a Miroku, 806e Baigetsu, tested in later scenes). `40 58 char 999 thr f1 f2 tt`: affection plus two flags. Used to fill the guide's unconfirmed branches |
| 1 | **script**: u16 offset table then segments (below) |
| 2 | FPK-format glyph subset: every SJIS char the scene's text uses (max seen 0x29E = 670 glyphs) |
| 3 | RPK-format subset (guess: ruby glyphs) |
| 4 | `CN2\0` address-form table (verified 2026-11-28, `tools/cn2.py`, `script/cn2.json`): the same 1344 bytes in all 277 scenes. 50 records of 20 bytes from 4 (id u32, three form offsets u32, two u16 thresholds: which form by relationship, guess), NUL-terminated pool from 1004 (49 strings: `{pn}さん`, `リーダー`, `{pn1}先生`..). `{prNN}` in dialogue draws character NN's form; `{pn}`/`{pm}` = given/surname, `{pn1}` `{pm1}` `{y1}` = name parts (guess). insert.py rebuilds the pool (relocated offsets, no per-string cap) into every scene and adds its digraphs to each subset. Proven in-game: `docs/boxes/address.png` |
| 5 | 6 bytes |

**Script block (verified: all 14,827 segments split and tokenize, `tools/scene.py` + `tests/test_scene.py`):**
u16 table, `u16[k]*4` = byte offset of segment k, `u16[0]*4` = table size; a trailing zero entry pads the table to
4 bytes. Segments are 4-byte aligned, NUL padded, end in `_`. **Pointer format: these u16 offsets only** (offset/4),
so a segment can grow if the table is rewritten; the scene MFP and SC_* MFP size tables follow.

Inside a segment: Shift-JIS text interleaved with ASCII commands. Numbers are variable-length decimal (the engine
reads digits until a non-digit: `w1`, `w10`, `w120` all occur). Grammar (`scene.CMD`, every segment parses):

| command | meaning (guess unless noted) |
|---|---|
| `r` | newline (verified by reading) |
| `w`, `w<n>` | wait for key / wait n frames; `wc` = `w` + `c` (page end), `w30c` also occurs |
| `c` | clear text window |
| `_` | end of segment (verified) |
| `【name】` | speaker tag, plain SJIS text (verified) |
| `l<base>(<ruby>)` | ruby over base text (verified by reading: `l切支丹(きりしたん)`) |
| `pr<nn>`, `pm`, `pn`, `pa` | name inserts: `pm`=surname, `pn`=given name (`pm　pnさん`), `pa` nickname?, `pr01/02..` = player name as the speaker calls him |
| `on`,`or`,`oa`,`op`,`ob` | prologue input prompts (name entry, age; scene 11, 141) |
| `ef<n>` + params `x±n y±n w±n h±n s<n> ci/co/bi/bo<n> cn bn ie is` | screen effect + rect; `ci`/`co` = character in/out, `bi`/`bo` = background in/out |
| `ch<5 digits>` | character portrait | 
| `bg<4 digits>` | background |
| `xa<5 digits>`, `xaw` | XA voice clip / wait for voice |
| `sbr<n>`,`sbi<n>`,`sbo<n>`,`si<n>`,`so<n>`,`se<n>`,`bk<n>` | sound effect / blackout fades |
| `mi<n>`,`mu<n>`,`mo<n>`,`mr<n>` | music in / select / out / resume |
| `fi`…`fo` | location caption (text between them, e.g. `fi礼拝堂fo`) |
| `foc`, `focw<n>`, `fz`,`fy`,`fq`,`fx`,`fs` | fades / screen modes |
| `esc<n>`, `escstop`, `escf<n>`, `ig<n>n<n>`, `sn<n>`, `ed` | effect script calls, ending |
| `Ψ`, `σ` (SJIS) | choice/list markers: `Ψwcσwc_` stubs end some scenes |

Text spans for the extractor = SJIS runs between commands; ruby becomes plain English (drop the reading).
Segments repeat heavily (emotion-input branches copy the same lines): dedupe by translation memory, keep ids per
segment.

**Lists after `_` inside a segment** (verified by reading, not yet by code): some segments carry data after their
`_`: `SC_S 141` seg 139 `Ψ` + 2-char province names (蝦夷陸奥…琉球, fixed 4 bytes each: hometown input), and the
staff-roll / per-episode cast lists (`SC_S 324` seg 44, `43` seg 14, `223`, `153`, `23`: `出演美里藍　…堀江由衣…`,
names with no separators; lengths must come from code or `EFCADV`). Found by `{00}` followed by text. Phase 4 must
read how the engine indexes these before changing their lengths.

## Data tables: fixed-width fields (verified by reading many records; `tools/fields.py`, `tools/peek.py`)

Every table below stores text as **fixed-width fields, padded with `　` (U+3000) and NUL-terminated**, inside
fixed-size records (MTP `'T'` record lists, or MFP entries). **No pointers**: the field is the slot, its byte
length the hard cap. Typical layout (items, `DAT/ITEM/E_ALL.MTP`, record stride 160): u8 index, u8 0x12, name
14 bytes + NUL, `(` reading 28 bytes `)` NUL, 3 description lines × 28 bytes + NUL each, then stats.
Readings (furigana line shown in detail views) are separate fields: in English they can be blanked or reused.

| family | files (all copies must be patched) |
|---|---|
| items/equipment | `DAT/ITEM/{E_ALL,WEAPON,ACCESARY,ITEM_U}.MTP`, `ITEM_E.MFP`; `DATY/SHOP/{E_ALL,WEAPON,ACCESARY,SIKI}.MTP`, `{WEAPON,ACCESARY,EQUIP,EQUIP2,COMPOSE,Y_HEN,SHOP_OT}.MFP`; `DATY/FIVE_BG/HEN_DAT.MFP` (copies of the item records) |
| skills | `DATY/FIVE_BG/SKILL.MFP` (descriptions, 32-byte lines), `DATY/FONT/{Y_WAZA,WAZA_IN}.MFP`, `DATY/FONT/SKILL/{Y_WAZA,WAZA_Y,HOUJIN}.MFP`, `DATY/FONT/HOUJIN.MTP`, `DAT/SYSTEM/{STAT_SCR,SIKI_SCR,HOUJIN}.MFP`, `DATY/COMP/{OMIT_SK.MTP,COMP.MFP}` |
| battle quotes | `DATY/FIVE_BG/{WIN_WORD.MFP,WINNER.MTP}` |
| other | `DATY/FIVE_BG/PLAN_DAT.MFP` (places), `DATS/ADV/NAME.MFP` (name-entry kana grid + defaults), `DATS/ADV/ADVSYS.MFP` (character names), `DATS/MEM/SAVELOAD.MFP` (memory card messages, one string per entry), `DATY/SHOP/NEWS_NUM.MTP` |

Each family has its own glyph subset (`DAT/FONT/ALL_ITEM.FPK`, `DATY/FONT/*.FPK`, `*.RPK`) to regenerate.

### Speaker table (verified 2026-11-28, D15)

`DATS/ADV/ADVSYS.MFP` entry 0: header (u16 count?, then u32 offsets), a u32 length list from 0x78 (name + NUL + id,
rounded to 2), records from 0x1D4: SJIS name, NUL, u8 character id, padding (`京梧\0\x01\0`). Never drawn: OV_ADV
0x800F9F70.. scans the page text up to `】` (81 7A), then 0x800FA020.. strcmps (0x800D0970) the cut name against
each record (count 0x80031ED0, nth 0x80031FBC) and stores the id byte after the match at +0x185E (speaker id). 83
names = speaker tags (some only in tags of one bank). Entry layout: u16 0x54 (kept), u16 n, n u32 record lengths,
records 4-aligned. **Done (session ax):** `insert.speakers()` rewrites each record with its tag's English, encoded
as the page encodes it (digraphs); it asserts one English form per JP tag and one id per English tag. Verified:
`tools/lua/watch_speaker.lua` logs the id (`*(0x80103B04)+0x185E`); s12 gives the same id sequence (0 1 0 1) on the
original and the build.

## MSCD bytecode (battle maps, tutorials, title cards; guess from reading, `docs/re/formats.md`)

`DAT/MAP/BATTLE.MFP` (502 entries: map captions `【場所】甲州街道【勝利条件】全ての敵を倒せ！`), `DAT/MAP/REI_ENEM.MFP`
(944: enemy skill names + readings), `DATS/EFFECT/EFCSLG.MFP` (battle tutorial pages), `DATS/EFFECT/EFCADV.MFP`
(chapter title cards `～東京魔人學園外法帖～ ≪終幕之儀≫`, per-episode cast credits `出演`). Text instruction:
`08 00 <u16 slot> <u16 len incl NUL> <SJIS bytes + NUL> pad to 4`. Jumps: op 5, u32 from the code start
(formats.md §MSCD). EFCADV and EFCSLG strings grow (`insert.GROWN_MSCD`, 40 letters); BATTLE/REI_ENEM stay in place.

## EXE and overlays (`tools/mips.py`)

`SLPS_033.30` (same bytes on all discs) loads at 0x80010000 (header t_addr), ~360 strings: battle UI, tutorial
menu, counter-skill trigger texts (`…で発動！！`), equipment prompts. Overlays load at **0x800ECBC8** (verified
statistically: lui/addiu targets of OV_ADV, OV_SLG, OV_DTL, OV_OP all match string offsets at that base);
OV_TALK at another base (~0x800EE000, to confirm). Strings sit at the start of each overlay:

| overlay | text |
|---|---|
| `DATY/OV/OV_OP.BIN` | title menu `始めから`/`続きから` (font-drawn, not graphics), peripheral warnings |
| `DATS/OV/OV_ADV.BIN` | name entry (`漢字 ひらがな カタカナ 英数記号`, `苗字 名前 あだ名`, default 緋勇 龍斗 ひーちゃん, birthday), `★感情入力 ★質問入力` |
| `DATS/OV/OV_TALK.BIN` | 3-char name plates (お　凛 … 京　梧), 8 bytes each |
| `DAT/OV/OV_SLG.BIN` | battle prompts (写せ身, skill learnt, move/facing prompts) |
| `DATY/OV/OV_DTL.BIN` | shop (購入 売却 下取購入), haiku menu (句詠み), episode notes |
| `DATS/OV/OV_MEM.BIN` | save file label `東京魔人学園外法帖　ファイル０　第０１話　レベル：００` (memory-card title), `古い データ 異常` |
| `DATS/OV/OV_DISC.BIN` | disc-swap messages |

Pointers (verified on samples): EXE menu strings through `.word` tables (`はい　　いいえ` 0x8001029C ← word at
0x800E3268; tutorial menu `戦術指南`… ← words at 0x800D4BD0-D8); overlay strings through `lui`+`addiu` (OV_OP
`始めから` 0x800ECC00 and `続きから` 0x800ECC0C built 5×; `tools/mips.py refs|words`). Strings are packed back to back:
English longer than the JP bytes needs relocation to free RAM (see Free space).

## Free space

The disc is a file system read by path (`\DATS\ADV\SC_S.MFP` strings in EXE and OV_ADV; files are looked up by
name, guess: CdSearchFile), so **files can grow**: mkpsxiso relays the LBAs (confirm in phase 3 by growing a file
and booting). Limits are RAM buffers, not disc space:
- script block / glyph subset per scene: load buffer sizes unknown; largest originals SC_S 111 script 0x1C4B8,
  glyph subset 0x29E glyphs. Find the buffers before letting English grow a scene (phase 5).
- EXE: 0x800E4000 end of image; overlays from 0x800ECBC8. Free RAM for relocated strings: to find (phase 5:
  stack/heap map in the emulator).
- Tables: fixed fields, no free space needed (or possible) inside a record.
