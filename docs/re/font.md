# Font and insertion (phase 5)

## Decision: digraph glyphs (verified in-game 2026-11-28, `work/qa/m5/s21`)

The ADV renderer draws 16x16 glyph cells at a fixed 16-px pitch, looking each Shift-JIS code up in the scene's
glyph subset (scene sub-entry 2, FPK, codes sorted: binary search guess). No code change is needed for English:
each cell holds **two 8-px letters** (Spleen 8x16, BSD-2, `fonts/`), and each letter pair gets a Shift-JIS code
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

**Limits (guesses: the largest originals; real buffers unmeasured):** script block 0x2CBB4 (SC_S 71), glyph subset
1,447 glyphs (SC_S 333), whole scene 0x45CA6. insert.py asserts them. Measure before the translation grows past.

## Dialogue box (measured, `work/qa/m5/s21/f004500.png` zoom)

Text starts at x=16; 19 cells are visible to the screen edge (x=320); the page-wait cursor sits near cell 18 on
the last line. Japanese lines run to 18 glyphs (36 letters).
