# File formats

All 191 data files are byte-identical on the three discs (`work/disc*/sums.txt`); only `SYSTEM.CNF`, the EXE name
(`SLPS_033.30/.31/.32`, same bytes), `2DISCn.DAT`, the FMV (`GEHOU_YO.STR` / `GEHOU_IN.STR` / ...) and the XA audio
differ. So text and graphics are built once and written into all three discs. No compression seen yet (guess:
none; TIMs and SJIS text appear raw inside the containers).

## MFP container (verified: `tools/mfp.py`, sizes chain exactly to the file end on every file tried)

`'M'`, flag byte, u16 count, then an entry table; entries follow, each aligned.

| flag low nibble | table | alignment |
|---|---|---|
| 1 | u32 size × count | 4 |
| 4 | u32 size (all equal), u16 id × count | 0x800 |
| 5 | (u32 size, u32 id) × count | 0x800 |

High bit (0x80) seen with 4/5 (sector-aligned, read by id). Containers nest: `DATS/ADV/SC_*.MFP` (flag 0x85,
id = scene number) holds one flag-1 MFP per scene.

## FPK font pack (verified on OPEN.FPK, ALL_ITEM.FPK, FONT1.FPK)

u32 count, u16 Shift-JIS code × count (little-endian u16, e.g. `40 81` = 0x8140 `　`), then count glyphs of 64
bytes: 16×16, 2 bpp, 4 bytes per row, pixel 0 in the high bits (MSB first), value 3 = background (0xFF rows are
blank). Guess: values 0..2 = ink/antialias levels. `DATS/ADV/FONT1.FPK` = 3569-glyph main font (includes
fullwidth Latin), `FONT2.FPK` second set. Each scene carries its own FPK-format subset (see text.md).

## RPK (guess)

Same header as FPK (u32 count + SJIS list); smaller glyphs, used for ruby/furigana (`ALL_RUBY.RPK`, scene sub-entry 3).

## MTP (guess)

`'T'`, 0, u16 count, u32 sizes; same layout as an MFP flag 0 table with a 'T' magic. Holds item/weapon/skill
records with SJIS names (`DAT/ITEM/*.MTP`, `DATY/SHOP/*.MTP`).

## TIM

Standard PS1 TIM inside MFP entries (backgrounds, portraits, UI). Not yet swept.
