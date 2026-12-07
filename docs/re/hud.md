# Battle HUD (session be)

## Turn counter (top-left `第壱戦`)

- `第` and `戦` are sprites in `DAT/TIM/SIM_PACK.TIM` (11x15 at 188,5 and 13x13 at 200,7; the phase-8 menus
  redraw first misread them as 熱戦 "Duel"). Now both blank (`tools/gfx_menus.py sim_pack`; was `Rd`, D25).
- The number is text: EXE 0x80024A08 reads the counter byte `*(u8 *)*(0x800E3B28)` (`tools/lua/turn_seq.lua`
  pokes it), builds the string at `[gp+0x8F8]+0x1EA` from the numeral table 0x800D4D28 (壱..拾, 2 bytes each;
  1-10: one entry, 11-19: 拾+unit, 20+: tens+拾[+unit]), width at +0x1E8 (0x24/0x34/0x44 = 1/2/3 cells),
  last value cached at +0x1F1, then draws it with 0x8003557C, slot `0xC | (n & 1)` (two texture slots by parity).
- English now (owner 2026-12-06 "widen the sprite"): `insert.TURN_CODE` (45 words at 0x80024A08, rejoins the
  draw at 0x80024B84) writes `Tu` `rn` + 1-2 number cells into a buffer at 0x800134C4 (was the dead
  `CD_newmedia` string) and draws "Turn 13" as text: 3-4 cells, width 0x44/0x54. Seen 2-21 and 99 in game
  (`work/qa/turn_seq3.png`); values over 99 show 99, but a 99 -> 100 poke drew blank (same jump artefact as below).
- Older English (superseded): `insert.CODE_PATCHES` (12 words) made it decimal in 1-2 cells. Tens " t" = numeral table (now
  " 1".." 9","10", "0 " in its 2 padding bytes 0x800D4D3C); units "u " + " 1" (for 11-19) = the unused debug
  printf format 0x80012EC4 (`敵人数 = %d ...`, JSON `drawn_as` gives it the numeral table's glyph packs).
  Seen 2-41 in game in sequence (`work/qa/tseq*`). Jumping the value by poke (1 -> 13) can leave a cell
  undrawn: the slot diff-updates; real play counts up by one.
- Terrain label (bottom-right) and unit names: battle MSCD strings (`DAT/MAP/BATTLE.MFP`). One-kanji strings
  (土 雪 泥 溝 侍 鴉 ...) were never extracted: see docs/status.md.
