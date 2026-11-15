# Text engine

## Prior work

No English (or other) fan translation of the PS1 game found (web search 2026-11-15). Nothing to build on.

## Scenario scripts `DATS/ADV/SC_{S,I,Y}.MFP` (verified by decoding: reads as dialogue)

Outer MFP flag 0x85, entry id = scene number. SC_S 99 scenes (ids 11-333; main story, ~1.4M script chars incl.
names), SC_I 88 scenes (ids 1610-2928), SC_Y 90 scenes (ids 311-2928). Each scene is a flag-1 MFP with 6 entries:

| # | content |
|---|---|
| 0 | u16 table (guess: flags / label ids per segment) |
| 1 | **script**: u16 table then segments (below) |
| 2 | FPK-format glyph subset: every SJIS char the scene's text uses (e.g. 0x90 or 0x29E glyphs) |
| 3 | RPK-format subset (guess: ruby glyphs) |
| 4 | `CN2\0` block (guess: character/portrait layout) |
| 5 | few bytes |

**Script block (sub-entry 1), verified on 3 scenes:** u16 table; `u16[0]*4` = byte offset of segment 0 = table
size; `u16[k]*4` = offset of segment k. Segments are 4-byte aligned, zero padded, mostly ending in `_`. Inside a
segment, text is raw Shift-JIS interleaved with ASCII commands (lowercase letters + fixed-width args):

- `【name】` speaker tag (plain SJIS), `r` newline, `wc` wait + clear (page end), `_` end of segment.
- `l<base>(<ruby>)` ruby, e.g. `l胸(ここ)`.
- Scene commands seen: `sbr0se048` (sound), `fz`, `ef15x+000y+000w+000h+000s3ci3` (effect + rect),
  `bg4373` (background), `ch02100` (character), `xa30318` (XA voice), `w10`/`w1` (wait), `mi0`, `mu42`, `mo3`,
  `focw30`, `fi<SJIS place name>fo` (location caption, e.g. `fi礼拝堂fo`). Argument widths still to pin down
  (needed for the extractor: a wrong count desyncs the rest).
- Choice text: probably in sub-entry 0/other segments (`Ψwcσwc_` looks like a choice stub). Not yet confirmed.

Consequence for English: the glyph subset (entry 2) must be regenerated from the English text the scene uses, and
each scene's text has a per-scene glyph limit to find (largest seen 0x29E = 670).

## Other text sites (Shift-JIS scan, kana-bearing runs; counts include noise in image files)

Main: `SC_S/SC_I/SC_Y`. Data tables: `DATY/FIVE_BG/HEN_DAT.MFP`, `SKILL.MFP`, `PLAN_DAT.MFP`, `WIN_WORD.MFP`;
`DAT/ITEM/ITEM_E.MFP`, `E_ALL.MTP`, `WEAPON.MTP`, `ACCESARY.MTP`, `ITEM_U.MTP`; `DATY/SHOP/*` (E_ALL, SIKI,
WEAPON, EQUIP, EQUIP2, COMPOSE, Y_HEN, ACCESARY, SHOP_OT, HOLYLAND); `DATY/FONT/*WAZA*.MFP`, `HOUJIN.MTP`;
`DATY/COMP/OMIT_SK.MTP`, `COMP.MFP`; `DAT/SYSTEM/STAT_SCR`, `SIKI_SCR`, `HOUJIN`; `DATS/ADV/NAME.MFP`,
`ADVSYS.MFP`; `DATS/MEM/SAVELOAD.MFP`; `DAT/MAP/BATTLE.MFP`, `REI_ENEM.MFP`, `MAP.MFP`; `DATS/SLG/CARD.MFP`;
EXE `SLPS_033.30` (~105 runs) and overlays `DAT/OV/OV_SLG.BIN`, `DATY/OV/OV_DTL/OV_OP.BIN`, `DATS/OV/*.BIN`.
Several tables exist twice (e.g. `DAT/ITEM/WEAPON.MTP` and `DATY/SHOP/WEAPON.MTP`): patch every copy.
Each table family has a matching FPK glyph subset (`DAT/FONT/ALL_ITEM.FPK`, `DATY/FONT/*.FPK`) to regenerate.
