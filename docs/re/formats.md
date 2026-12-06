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

## MSCD (verified: VM read, `tools/mscd.py` walks every entry of EFCADV/EFCSLG/EFCSIKI/BATTLE/REI_ENEM)

Entry magic `MSCD`, u32 3, u32 size (= code end), u32 ?; code from 0x10. VM `SLPS 0x8003A314`, dispatch table
0x800111B8 (ops 5-14), each instruction 4-aligned (pad bytes are not always 0): 5 jump `u32 @4` = target offset
from the code start (0x10; targets land on an instruction or the end) 8 bytes; 6 host command `4 + u16 @2`;
7 variable op 12 (sub-op u16 @4, table 0x800111E0); 8 text `08 00 <u16 slot> <u16 len incl. NUL> <SJIS + NUL>`
(VM stores the string pointer in slot table [slot]); 9 compare 12 (true -> skip the next instruction); 10/11/12/13/14
host commands of 4/8/12/16/20 bytes (VM yields with the pointer; the args are (flag, value) u16 pairs, no offsets
seen). Only op 5 carries an address, so strings can grow: `mscd.rebuild` re-lays the code and relocates jumps.
Used by `DAT/MAP/BATTLE.MFP`, `REI_ENEM.MFP`, `DATS/EFFECT/EFCSLG.MFP`, `EFCADV.MFP`, `EFCSIKI.MFP`.

**Battle rewards** (read 2026-12-06, matches ~35 guide reward lists; not traced in code): each BATTLE.MFP entry
(= battle id) sets op-7 vars 2..12 in a run: turn limit 1, turn limit 2 (usually 5, 7), money for the three turn
ranges, then three (category, index) item pairs. Category 27 = `ITEM_U.MTP` (index = byte before the name), 26 =
accessories, other values = weapon/armor type; for those two the pair is the two bytes 3 and 2 before the name
field in `ACCESARY`/`WEAPON`/`E_ALL.MTP`. Other var 2..12 runs exist in the same scripts: the reward one is the run
whose money values fall (e.g. 400/200/100).

## FPK font pack (verified on OPEN.FPK, ALL_ITEM.FPK, FONT1.FPK)

u32 count, u16 Shift-JIS code × count (little-endian u16, e.g. `40 81` = 0x8140 `　`), then count glyphs of 64
bytes: 16×16, 2 bpp, 4 bytes per row, pixel 0 in the high bits (MSB first), value 3 = background (0xFF rows are
blank). Guess: values 0..2 = ink/antialias levels. `DATS/ADV/FONT1.FPK` = 3569-glyph main font (includes
fullwidth Latin), `FONT2.FPK` second set. Each scene carries its own FPK-format subset (see text.md).

## RPK (guess)

Same header as FPK (u32 count + SJIS list); smaller glyphs, used for ruby/furigana (`ALL_RUBY.RPK`, scene sub-entry 3).

## TIM

Standard PS1 TIM inside MFP entries (backgrounds, portraits, UI). Not yet swept.
