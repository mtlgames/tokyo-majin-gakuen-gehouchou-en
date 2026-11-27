# File formats

All 191 data files are byte-identical on the three discs (`work/disc*/sums.txt`); only `SYSTEM.CNF`, the EXE name
(`SLPS_033.30/.31/.32`, same bytes), `2DISCn.DAT`, the FMV (`GEHOU_YO.STR` / `GEHOU_IN.STR` / ...) and the XA audio
differ. So text and graphics are built once and written into all three discs. No compression seen yet (guess:
none; TIMs and SJIS text appear raw inside the containers).

## MFP container (verified: `tools/mfp.py`, sizes chain exactly to the file end on every file tried)

`'M'`, flag byte, u16 count, then an entry table; entries follow, each aligned.

| flag low nibble | table | layout |
|---|---|---|
| 1 | u32 size × count | packed, each entry aligned |
| 2 | u32 slot stride, u32 used size × count | slot k at start + k·stride |
| 3 | u32 slot stride | every slot full (size = stride) |
| 4 | u32 size (all equal), u16 id × count | packed, aligned |
| 5 | (u32 size, u32 id) × count | packed, aligned |

Flag bit 0x80 = 0x800 (sector) alignment, else 4 (flags seen: 0x01 0x02 0x81 0x82 0x83 0x84 0x85). All 129 MFPs
on the disc parse to their file end (`tests/test_recon.py`). Containers nest: `DATS/ADV/SC_*.MFP` (flag 0x85,
id = scene number) holds one flag-1 MFP per scene.

## MTP record list (verified on the item tables by record stride)

`'T'`, 0, u16 count, u32 record size × count, then records aligned to 4 (size 158 → stride 160, 165 → 168).
Some files' count/size table holds odd values (E_ALL: one size reads as text bytes): treat the header as a hint
and locate records by stride; phase 4 pins each file.

## MSCD (guess from reading)

Entry magic `MSCD`, u32 3, u32 size, u32 0x12, ...: a u16-word bytecode (instructions like `07 00 <op> 00 <u32>`,
`0b 00 ..`, `0c 00 ..`). Text instruction `08 00 <u16 slot> <u16 len incl. NUL> <SJIS + NUL> <pad to 4>`. Used by
`DAT/MAP/BATTLE.MFP`, `REI_ENEM.MFP`, `DATS/EFFECT/EFCSLG.MFP`, `EFCADV.MFP`, `EFCSIKI.MFP`.

## FPK font pack (verified on OPEN.FPK, ALL_ITEM.FPK, FONT1.FPK)

u32 count, u16 Shift-JIS code × count (little-endian u16, e.g. `40 81` = 0x8140 `　`), then count glyphs of 64
bytes: 16×16, 2 bpp, 4 bytes per row, pixel 0 in the high bits (MSB first), value 3 = background (0xFF rows are
blank). Guess: values 0..2 = ink/antialias levels. `DATS/ADV/FONT1.FPK` = 3569-glyph main font (includes
fullwidth Latin), `FONT2.FPK` second set. Each scene carries its own FPK-format subset (see text.md).

## RPK (guess)

Same header as FPK (u32 count + SJIS list); smaller glyphs, used for ruby/furigana (`ALL_RUBY.RPK`, scene sub-entry 3).

## TIM

Standard PS1 TIM inside MFP entries (backgrounds, portraits, UI). Not yet swept.
