# Debug tool notes (phase 2)

## Leftover debug menus (guess, data only)

`DATS/DEBUG/` holds four FPK glyph subsets (`SCSEL`, `TALKSEL`, `SHOWSEL`, `DATATEST`) for debug menus whose code
is stripped (no file names or menu strings in the EXE or any overlay). We build our own warp instead.

## Game state and modes (verified by running, 2026-11-28)

- `G = *(u32 *)0x800E3BE0` (= `*(gp+0x9b8)` in EXE code) = `0x801FEBA8` on every run seen.
- `G+0x100` u16 **mode**: index into the EXE table at `0x80011654` (26 function pointers), dispatcher
  `0x80045630`; `G+0x102` previous mode, `G+0x104` sub-step (reset on change). A mode function runs its own loop
  and returns to the dispatcher only when it sets a new mode, so a write while a mode runs is ignored: overwrite
  the mode the game just picked instead (`tools/lua/set_mode.lua`, from the title's New Game).
  Seen: 13 title, 2 ADV (OV_ADV; also the between-episode hub menu), 4 town / talk map, 6 load (memory card),
  7 save, 8 card check before save, 9 scroll (episode summary), 11 load-done -> ADV, 14 movie (OV_MOV),
  23 SLG battle (from New Game: ep 1 map), 25 opening text, 0 back to title. Others black from New Game.
- `G+0x10c` bank (0 `SC_S`, 1 `SC_Y`, 2 `SC_I`), `G+0x10e` scene id, `G+0x110` episode, `G+0x112` part.
  OV_ADV `0x800EDAF0` loads `G+0x10e` via `0x800EEA44(scene id)`: path = table `0x80103958[bank + 4]`, entry looked
  up by id in the outer MFP header (`0x80031D08`). Elsewhere `G+0x10e = ep*10 + part` (OV_ADV `0x800EDA70`..).
- New Game (title: left, circle) writes scene 11 at about frame 3356 of a cold boot and OV_ADV reads it ~30
  frames later: `tools/debug/warp.lua` overwrites the id in that window. Each episode's first scene (`N1`)
  starts with `esc00N`, the episode title card, so a warp to `N1` shows the card.
- Input: **R1 advances ADV text** (circle and cross do not); circle confirms in menus. Name entry: Start moves the
  cursor to 終了, the confirm box defaults to いいえ (start, left, circle); a second entry asks for the reading.
  Default name 緋勇 龍斗.
- Episode flow seen: scene 13 end -> mode 9 (episode summary scroll) -> 14 (OP movie) -> 8/7 save prompt ->
  next episode. Continue (title: right, circle, then circle on slot 1 and the file) loads into the hub menu
  (予定入力 / 寄り道 / 記録 / 設定 / 次の話へ).

## File reads (verified with `tools/lua/trace_loads.lua`, needs `--debugger`)

EXE `0x8003120C` read(path, byte offset, size, dest) (sprintf + CdSearchFile, then the sector reader
`0x800316E8`); `0x80031DF0` read_entry(path, MFP header, entry id, dest); `0x80031804` read_whole(CdlFILE *, dest).
`tools/lba.py DISC.bin [LBA]` maps sector numbers to files.

## Memory card save (verified on a game-written save, `work/saves/ep01_end.mcd`)

- One 1-block file `BISLPS-03333_00` (`_01`.. for other slots, guess). Title frame text e.g.
  `東京魔人学園外法帖　ファイル１　第　２話　レベル：　１`.
- The block is written straight from RAM: save offset k = RAM `0x801FCCDC + k` (body from 0x200 matched RAM).
- **Checksum** (OV_MEM `0x800F1FDC`, check at `0x800F1F80`): over save[0x100:0x1EBB], byte XOR at 0x1EBB and
  byte SUM (low 8 bits) at 0x1EBC. Verified: recomputing both on the game's save gives the stored bytes.
- Body from 0x100 (`tools/debug/save.py`): u16 0x102 / 0x104 / 0x108 = 2,1,2 after ep 1 and 3,2,3 after ep 2
  (next episode, episode, next episode: guess from two saves); u16 0x10C changes (play time?); names at 0x110
  (surname 緋勇), 0x118 (reading), 0x126 (given 龍斗), 0x12E (reading); character records from 0x13C. Bytes
  0x6C8-0x6EA and 0x854-0x85E changed between the two saves (affinities?). Header 0x80-0xFF = icon pixels.
- Edited save test (2026-11-28): ep01_end with the three words set to 5,4,5 and the checksum fixed loads with no
  error, but Continue went mode 6 -> 11 -> **0** into an SLG battle (甲州街道, 勝利条件 全ての敵を倒せ) instead of
  the hub (the unedited save goes 6 -> 11 -> 2, hub). So mode 0 = SLG and the post-load mode 11 picks hub or
  battle from save fields not yet mapped: diff more saves (one per episode / one mid-episode) to find them.
