# Font and insertion (phase 5)

## Decision: digraph glyphs (verified in-game 2026-11-28, `work/qa/m5/s21`)

The ADV renderer draws 16x16 glyph cells at a fixed 16-px pitch, looking each Shift-JIS code up in the scene's
glyph subset (scene sub-entry 2, FPK, codes sorted: binary search guess). No code change is needed for English:
each cell holds **two 8-px letters** (Spleen 8x16 until D41; now PT Sans Narrow 14, the description glyphs, each centred in 8 px: `font.cell`), and each letter pair gets a Shift-JIS code
from a pool of kanji codes that no Japanese text uses (`font.pool`, ~3,500 codes; a full marker build uses 178).
Why not a VWF: every table field is a fixed byte slot, and a digraph costs 1 byte per letter, the same as a
single-byte VWF would; the 8-px pitch exactly doubles the letters per Japanese glyph in every box and field. D4
(engine work before abbreviation) still holds: scenes can add lines and pages.

- Pairs pad odd runs with a space; `"  "` uses `　` (0x8140). Non-ASCII chars in English text (【 】 Ψ σ) keep
  their own codes; `[xx]` is a raw byte.
- Letters use pixel columns 0-6; column 7 is the gap (test asserts it; `—` alone joins). Ink value 0 (white),
  background 3. No shadow: legible on the dark text band; check bright backgrounds in phase 8.
- Runtime names (player name inserts `pm`/`pn`) and odd lengths: still to settle (name-entry font, phase 5 open).

## Scene insertion (`tools/insert.py`, called by `build.py`)

Per scene: script block rebuilt from the pages; glyph subset = glyphs other code draws in the scene (subset codes
the original text never uses: emotion-input menu chars etc., kept) + every code the new text draws (digraphs
rendered, Japanese from the old subset or FONT1/FONT2). Ruby readings are not counted (they use the RPK subset).

**Scene index copy:** `DATS/ADV/ADVSYS.MFP` entries 5/6/7 are byte copies of the SC_S / SC_Y / SC_I headers
(size, id per scene); the game seeks scenes through them. A grown scene without the copy updated loads the wrong
sectors (white blocks, then a hang). insert.py rewrites them. Other sector-aligned MFPs have no such copy
(searched every file); BGCRS/BGPIC/BGSCR/CHR headers are also in ADVSYS (entries 2/4/3/1) if those ever change.

**Limits (measured, session ax):** OV_ADV `0x800EEA44` mallocs the whole scene (`0x8001470C(size, tag 3)`) and reads
it into that block; script, glyph subset etc. are used in place (pointers at ctx+0x8C..0xA0), so there is no separate
script or subset buffer: SC_S 333 with 1628 glyphs (original max 1447) draws correctly (`work/qa/p7/s333`). The cap
is the heap: SC_S 71 (largest, 0x45CA6) leaves 0x656EC free, unchanged over 35k frames of play, and BG loads use
0x1B000 of that free tail as scratch. insert.py caps a scene at 0x60000.

## Heap (`tools/heap.py RAM.bin` walks it)

EXE heap from `*(0x800118F0)` to `0x801FA620` (init 0x80014B98), first-fit block list, sentinel node `0x800E3E40`;
node +0 next, +4 prev, +8 = bit31 used | tag<<24 | size; data at +0xC. ADV blocks in scene order: fixed tag 4/5
blocks, the scene (tag 3) at 0x8010AF04, then tag-13 / tag-5 / tag-0 / tag-8 blocks that follow it (so their
addresses move with the scene size), then one free tail.

## Data strings and glyph packs (verified in-game 2026-11-28, `work/qa/m5/{hub3,sched,b000,save_menu,config}`)

`script/data/` strings are written **in place**: every SJIS run becomes letters at its byte width, ASCII bytes
(often a record byte the extractor grew over: `"美弥` = index 0x22 + name), `【】Ψσ`, `　` padding and raw bytes stay
where they are, padding to `max` with `　` if the Japanese was `　`-padded, else NUL. All byte-identical copies
(`files`) get it. Marker tags are `#NNNNN` (5 digits: few digraphs), id map `work/marker_ids.tsv`; a marker tag
on screen also tells which copy of a table the screen reads (the equip weapon name comes from
`DATY/SHOP/WEAPON.MFP`, not `DAT/ITEM/WEAPON.MTP`; zoom x3 before reading a tag: the Spleen `0` looks like `8`).
A digraph code can be a kanji some pack already holds (the pool skips kana-less fields: 坤 0x8DA3 in SK_FONT):
insert.py gives that pack the digraph glyph (before the fix the skill detail's last cell drew 坤).

Fonts the screens draw from (marker build shows English in each):
- **FONT1.FPK / FONT2.FPK** = JIS level 1 / level 2 full fonts (3569 + 3387 glyphs, every pool code is in one):
  the memory-card load/save screens and other menus draw from them by code. insert.py overwrites each digraph
  code's kanji in place (size unchanged; no Japanese text uses pool codes).
- **Table packs** (`DAT/FONT/*.FPK`, `DATY/FONT/*.FPK`, 20 files): a pack that holds every glyph a changed string
  drew gets the new digraphs, each **in the slot of an evicted kanji** (session o): kanji that no Japanese text
  left in the build draws, rarest in the script first; the rest of the digraphs are appended, so most packs grow
  (decision D24, build log `work/build_log.txt`: PLAN 1621 -> 1853, STATIC 1771 -> 1983, Y_FONT 1222 -> 1554,
  ITEM 140 -> 457, FINISH 118 -> 276, ALL_ITEM 1767 -> 1822; COMPOSE / EX_PLAN / SAMPLE / EX_BUKI grow too but no
  EXE / overlay names them). Screens checked on the grown packs (session bb, `tools/debug/trace_loads.sh`, shots
  `work/qa/tl/heap_sheet.png`): every menu loads PLAN.FPK (+ SIKI / EXTRA) and draws; b000 loads STATIC.FPK and
  draws. Y_FONT / DATY ITEM / FINISH screens still to trace. History: `DAT/FONT/STATIC.FPK` (battle) grown by 144 glyphs
  (0x2520 bytes) shifted the battle heap by exactly that and the game hung on 戦術指南 (EFCSLG entry 1138 loads,
  then the MSCD VM at 0x8003A35C waits forever) and on 志士一覧. Kana, symbols and common kanji stay: the player's
  name (runtime, from the save) draws from the same packs and went blank when an early build dropped all kanji.
  A player name in a rare evicted kanji draws a letter pair in battle (decision D14).
- EXE strings (title menu `OV_OP`, schedule command tiles `休息`.., battle help) render through these too.
- **Packs inside MFPs** (`insert.EMBEDDED_FPK`, found by scanning every MFP entry for the FPK layout): `DATS/SYSTEM/
  DISC.MFP#0` (the 23 glyphs of the 3 OV_DISC messages; without it the disc-swap box drew solid white),
  `DATS/TALK/KEEP.MFP#0` (99 glyphs: talk-map / OV_TALK names, effect unverified), `DATY/FONT/EX_BUKI.MFP#0-16`.
  Same rule as table packs. DISC.MFP is loaded whole at 0x800EDACC (after OV_DISC); it grew 23 -> 153 glyphs in
  the marker build with no visible problem.
- **EXTFONT.MFP (fixed session az, `work/qa/p7/{roll2,name5}`)**: 40 TIMs, one 256x256 4bpp sheet per SJIS lead
  byte (EXE table 0x80011008: 81-84, 87-9F, E0-EA), cell = low byte, nibble = the 2bpp value. EXE 0x80034244 reads
  one entry from disc and copies a cell back to 2bpp (0x8003418C); 0x80034340 builds the player-name glyph buffer
  (`*(0x800E4190)`: u32 n, codes, glyphs) from it, and the staff roll draws through it. insert writes every
  digraph into its cell (`font.ext_put`). EXTRUBY.MFP (81-83, 8 px, 0x80034488) is the same for ruby kana.
- **Name-entry labels (OV_ADV, overlay at 0x800ECBC8)** draw from the scene subset, falling back to FONT1.FPK
  (loaded whole at 0x80172564 on that screen; level-2 codes are not there). insert adds the English digraphs of
  every changed `ADV_DRAWN` string (JP drawable from subset or FONT1) to each scene whose kept glyphs prove such
  a screen is drawn there; before: white / grey cells.
- **Staff roll (EFCADV entry 12, `ending_324` f27000-33000, session ay; fixed by EXTFONT)**: drew some digraphs as a
  white box (`21`, `OX` of "21st Century FOX") or a kanji (`Ta` of "Tamotsu"). Its JP glyphs are FONT1+FONT2 codes
  (732 + 22 of 754). At the roll, RAM holds ALL_ITEM.FPK (0x8013A514, built: has `Ta`, lacks `21`/`OX`) and the
  SC_S 324 subset (0x8010EE40, 744). The kanji `Ta` sits at 0x8013A388 byte-equal to the original FONT2 glyph, which
  is nowhere on the built disc: written by 0x8003418C (VRAM 4bpp -> RAM 2bpp read-back), first at f3476 = the same
  RAM glyph-buffer family as the name-entry bug. Next: dump VRAM at the roll (where the glyph atlas lives, who
  uploads it from which file), then put the roll's digraphs in that source.

## Proportional text (VWF) for item descriptions (session ca, 2026-12-07, owner: fuller descriptions, game-like font)

Table text draws through **0x8003557C** (a0 slot, a1 string, a2 x, a3 y; probe `tools/lua/watch_text.lua`): the
glyph upload loop 0x80035460 copies each code's glyph from the pack into a VRAM atlas cell (one cell per code,
`work/qa/vwf0/atlas.png`), then one 16x16 SPRT per code at x, transparent background; x += 8 for codes
0x8740-0x8784 (0x800359EC), else 16. Bytes that lead no 2-byte code are skipped. The slot's cell count (+2) =
strlen / 2 (0x80033F54), and the loop stops past it. Equip detail draws one call per line (slots DC/DD/DE, x 86,
y 106/124/142).

`insert.VWF_CODE` (47 words incl. a 32-byte width table, in TURN_CODE's dead tail 0x80024ABC; hooks
`insert.VWF_HOOKS`): bytes 0xA0-0xDF (half-width kana: never in this game's text) are one letter each, drawn as
code 0xFA00|byte, x += its 4-bit width; strlen there counts them twice so the cell count is right. Description
lines (`batches.desc_lines`) are encoded so (`font.PROP_SINGLE`, 64 letters by use); others (J Q U V X Z [ ] ( ) !)
take a 2-byte 0x87xx code, which the game already steps by 8 (only FONT1 holds glyphs there: kept out of the FONT1 /
EXTFONT writes). Font: PT Sans Narrow 14, quantised to the 2bpp shades (comma tail hand-set). A line = 28 bytes and
176 px (`desc.fits`): ~27 letters, vs 22 in digraph cells; the game's own full-width Latin (FONT1, ~8 px a letter)
fits only ~23. Packs grow by the ~100 letter glyphs only (PLAN 1911, STATIC 2046, ALL_ITEM 1865). A first try with
2-letter proportional cells (~800 unique) grew PLAN to 2559 and every menu hung (heap, D24). Seen: equip detail,
shop (`work/qa/regen/eq_detail|shop_sell`). Not seen: the battle item / drop box (routes fail).

### Item names + the list routine (D41, session cb)

Item names (14-byte field above a description run, `desc.names`, 3696 ids, `batches.name_lines`; the few whose
rare letters overflow the field stay digraphs) are encoded as proportional letters too. List rows and equip slots
draw through a second routine family: upload **0x80035E14**, draw **0x80035F30** (69 refs; 12-px cells: the 16x16
glyph drawn at 3/4 scale; x at 0x18(sp), += 12 per code, vertical mode y += 12). `insert.VWF2` rewrites its byte
tests in place (no free space needed: the ASCII / lead / letter tests reordered, letter = lead 0xFA and the string
pointer stepped back so the existing `lbu` reloads the byte as the code's low half); draw also keeps the first
byte at 0x2C(sp) (unused slot) and the advance calls `VWF2_W` (0x8001339C, after NAME_ROT_CODE over intr.c's
error strings + the DMA error's MADR format): 3/4 of the VWF_TABLE width (w - w/4), else 12. armips source:
`tools/vwf2.asm` (words copied into insert.py). A third family (upload 0x80036678 / draw 0x80036794, 1 EXE
ref) is not patched: not seen drawing item names. Seen: shop buy / sell lists, equip list + slot bar, equip
detail, hensei. Not seen: battle item menu / drop box (routes fail).

## Dialogue box (measured, `work/qa/m5/s21/f004500.png` zoom)

Text starts at x=16; 19 cells are visible to the screen edge (x=320); the page-wait cursor sits near cell 18 on
the last line. Japanese lines run to 18 glyphs (36 letters).
