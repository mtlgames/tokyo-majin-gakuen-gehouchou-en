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
  7 save, 8 card check before save, 9 scroll (episode summary), 11 load-done, 14 movie (OV_MOV), 0 SLG battle
  (OV_SLG; after a load it reads the battle id from the save; from New Game it falls straight back to 13).
  Corrections (2026-11-28, cold-boot runs): 23 from New Game hangs (no more frames), 25 stays black, 9 never
  showed in the s13 -> 14 run (R1+circle taps) and 9 / 8 set from New Game pass on to 14 / 7.
- `G+0x10c` bank (0 `SC_S`, 1 `SC_Y`, 2 `SC_I`), `G+0x10e` scene id, `G+0x110` episode, `G+0x112` part.
  OV_ADV `0x800EDAF0` loads `G+0x10e` via `0x800EEA44(scene id)`: path = table `0x80103958[bank + 4]`, entry looked
  up by id in the outer MFP header (`0x80031D08`). Elsewhere `G+0x10e = ep*10 + part` (OV_ADV `0x800EDA70`..).
- New Game (title: left, circle) writes scene 11 at about frame 3356 of a cold boot and OV_ADV reads it ~30
  frames later: `tools/debug/warp.lua` overwrites the id in that window. Each episode's first scene (`N1`)
  starts with `esc00N`, the episode title card, so a warp to `N1` shows the card.
- Input: **R1 advances ADV text** (circle and cross do not); circle confirms in menus. Name entry: Start moves the
  cursor to 終了, the confirm box defaults to いいえ (start, left, circle); a second entry asks for the reading.
  Default name 緋勇 龍斗.
- Episode flow seen: scene 13 end -> (9 episode summary scroll, not seen again) -> 14 (OP movie) -> 8/7 save
  prompt -> next episode. Continue (title: right, circle, then circle on slot 1 and the file) loads into the hub
  menu (mode 2: 予定入力 / 寄り道 / 記録 / 読込 / 設定 / 次の話へ), the town (mode 4) or a battle (mode 0); the
  file card stays up 500-850 frames after that mode change. 予定入力: tabs 休息 修行 学問 探索 (L2/R2), triangle =
  equipment (武器 装壱 装弐 大神 tabs), square = a second screen, R1 a third. 寄り道 is locked until ep 2 ends.
- Pad: `*(u32 *)0x800E3AA8` -> +0x24 held bits, +0x26 previous (new press = held & ~prev): circle 0x20,
  cross 0x40, triangle 0x10 (RAM copies at 0x801FAD34/36).

## Warp tool (`tools/debug/warp.lua`, `scenes.txt`, `regen.py`)

Kinds `adv` (New Game + scene-id overwrite), `mode` (New Game + next-mode overwrite), `save` (Continue from a
card, optionally edited by `regen.py` with `card=BASE+epN+OFF=VAL`), options `route=`, `until=MODE`, `disc=`,
`dark=1`. Each run logs `warp: ok` only after mode (and bank / scene) match and the screen is not black; then a
proof shot `warp.png` and `work/states/<name>.sstate`. `python -X utf8 tools/debug/regen.py [glob..]` runs the
list in parallel (12 at a time: ADV ~1 s of wall time per entry; all 800 entries ~30 min).
- **Scripts always start at segment 0** (OV_ADV `0x800FA0A0`); then a per-scene flow program (sub-entry 0, VM at
  OV_ADV `0x800FB100`, 7 states, sets story flags through EXE `0x800459DC(id & 0x7FFF, bit 0x8000)`) picks the
  next segment. 33 scenes start with 1-4 empty segments and still play from a warp; **s212** (4 empty) stays
  black: its flow waits on something the ep 21 battle sets. Reach it later via s211 (choice, then a battle-prep
  grid at part 2) once that battle can be won headless.
- **Town (mode 4)**: d-pad moves between signs; circle acts only when the sign's slot has an event: OV_TALK
  `0x800EE2CC` sets bank = page + 1 (SC_Y / SC_I) and the scene id from the slot table, triangle flips the page
  (episode >= 27). So the town's destinations are the SC_Y / SC_I scenes, all warped as `adv` entries.
- **Top loop** EXE `0x80013D68` switches on byte `0x800E3A8C` (= gp+0x864, gp `0x800E3228`): 2 = game modes
  (dispatcher `0x800455E0` starts at mode = byte `0x800E3A8D`, loops while `0x3A8C` == 2), 1 = OV_DTL subsystem
  (`0x80046010`; sub-screen `0x3A8D` 1-9 through a table at `0x800D4F08`; sub 5 loads another overlay). OV_DTL
  holds the shop (購入 売却 下取購入), haiku menu and episode notes. The town sets `3A8C=1, 3A8D=5` when
  G+0x106 == 2. Poking 1 / 1-9 at a hub mode change gave hub or black screens: the sub-screens need their own
  arguments, so **shops are not reachable yet** (next: trace a town event that opens 如月骨董品店, or the `3A8D`
  writers in OV_ADV / OV_TALK, to learn the shop id field).
- **Hub unit grid** (予定入力, OV_DTL sub 2): `*(0x800E3C44)+0x13B` = selected unit (grid column-major),
  `*(0x800E3C3C)+0x6C` = unit-screen page (9 = portrait; page-9 key help EXE 0x80058CE8: unit 6 作成, unit 10 詠む).
  OV_DTL's files (COMP, WINNER, BTL_END..) are listed at EXE 0x80011FD8 (docs/status.md session r).
- **Items** (2026-11-28): save 0x1BE0 = record count, records of 4 bytes from 0x140F (`save_layout.txt`); the hub
  copies them into per-owner lists at `*(0x800E3D08)` +0x95A.. (counts +0x1AF4 shared, +0x1AF6 owned). `eq_test`
  (card edit, 4 items) opens the equip list with items, square = item detail. `tools/ramgrep.py RAM.bin REGEX`
  greps a RAM dump's disassembly (overlays included) for a field's readers/writers.
- **Battles**: battle id = `B+0x125E` (save `0x135E`), `B = *(u32 *)0x800E3AB0 = 0x801FCDDC`; OV_SLG `0x800ED604`
  loads `DAT/MAP/BATTLE.MFP` entry id (502 entries, all load; 500 = ラーメン洞 joke map) and a MAP.MFP map. An
  ep1-end card with episode words 5..14 loads into the battle (mode 0); 2 / 4 go to the hub, 3 to the town.
- **探索 result popup** (2026-11-28): 予定入力 grid, R2 to tab 4 探索 (check the tab: taps drop), start = 実行.
  The 実行 path (EXE 0x8009783C) registers window 6's content callback 0x8009944C (name は / place から / item /
  を入手しました!!, place = PLAN_DAT entry 0 at `*(0x8010B8B8)+0x195`, item pair from entry 1 record 14 at +0x196)
  when +0x13A == 1, and shows it with a yes/no only when `*(0x8010B8B8)+0x194 == 1` (found). Force it:
  `poke_at.lua AT=40 POKES={{{0x8010B8B8,0x194},1}}` from the frame start is pressed (state
  `work/states/search_result.sstate`). Other grid (編成, state byte `*(0x800E3C44)+0x12C`, table 0x8001292C) cases
  17/18 = the 作成 / 詠む flow.
- **Shikigami activation** (2026-11-28): slot array `*(0x800E3B58)` (= gp+0x930) -> +0 slots of 0xDC (+0x64: 1
  loaded, 2 triggered). Battle sub-mode `*(0x800E3AF0)+1` picks the handler (table 0x800D4C10: 1 = phase machine
  0x800EE2F4, state `*(0x800E3AF0)+9`, table 0x800ECD18); phase 21 -> 22 (when `*(0x800E3B28)+1 == 1`) -> 23
  scans for slots == 2 and plays the cut-in (name top, attack line bottom). From `reijou_siki2`: route
  `10 -;8 circle`, `poke_at.lua AT=200 POKES={{0x80147A78,2},{{0x800E3B28,1},1},{{0x800E3AF0,9},0x16},{{0x800E3AF0,1},1}}`
  (slot 0 at 0x80147A14 on that state). Unit-action machine OV_SLG 0x800EFDF4 (state s3+1, table 0x800ECE28;
  `tools/lua/slg_state.lua` logs / forces it): case 0x15 runs the trigger check 0x8002E794.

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
  the hub (the unedited save goes 6 -> 11 -> 2, hub). So mode 0 = SLG; the map is the battle id at 0x135E (above,
  `tools/debug/save_layout.txt`). Edited saves load with no corruption message (all 502 battle entries).
