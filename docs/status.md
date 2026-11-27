# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool in progress (ADV warp + save checksum done 2026-11-28). Last build: none.
- **Done:**
  - Step 0 and phase 1 (recon, graphics survey): see `docs/re/`.
  - Phase 2 so far (`docs/re/debug.md`): game state `G` (0x801FEBA8), mode word and mode table, scene fields, file
    read API (`tools/lua/trace_loads.lua`, `tools/lba.py`). `tools/debug/warp.lua` reaches any ADV scene by bank +
    id from a cold boot (verified 11, 13, 21, 23 with shots). Memory card: `tools/debug/mcd.py` (blank card, list),
    `tools/debug/save.py` (show / set episode / set u16 field, fixes the XOR+SUM checksum; `tests/test_debug.py`).
    Game-written saves `work/saves/ep01_end.mcd`, `ep02_end.mcd` (gitignored; regenerate: warp to 13 / 23, mash R1
    to the save prompt at mode 7, mash circle with `--sav work/saves/blank.mcd`).
  - Input facts: R1 advances ADV text (circle does not); New Game = left+circle at the title; Continue = right,
    circle, then circle on slot 1 and the file -> hub menu (予定入力/寄り道/記録/設定/次の話へ).
- **Next (phase 2):**
  1. Map the save fields that pick hub vs battle after load (edited ep5 save went into an SLG battle, mode 0):
     diff more game-written saves (ep3+, one taken mid-episode); find the battle id (trace `BATTLE.MFP` /
     `DAT/OV/OV_SLG.BIN` reads with `trace_loads.lua` in mode 0) so a `battle` warp kind can pick any map.
  2. Add warp kinds: `save` (boot `--sav` an edited card, Continue, then a menu route) for hub, 予定入力, 寄り道 /
     town (mode 4) and its shops, 記録 (save/load), 設定 (config), status/equipment screens; `mode` (New Game
     redirect, `tools/lua/set_mode.lua`) for opening (25) and battle; ending/credits (scenes 324, 333 + mode after).
  3. Fill `tools/debug/scenes.txt` with every SC_S/SC_Y/SC_I id (`work/sclist.txt` from `tools/scene.py`), check
     SC_Y/SC_I ids load (bank 1/2 untested), then a one-command "regen all" that warps each entry in parallel,
     asserts the scene RAM field, saves `work/states/<name>.sstate` and one shot each (the done-when proof).
- **Open bugs:** none.
- **Waiting on the user:** (not blocking) keyboard input in the PCSX-Redux window not tested by hand (headless
  scripted input works). Default taken: single-kanji skill-effect bursts and mantras (EFCEAT) stay as decorative
  calligraphy, caption-like phrases get redrawn; background scenery signs stay. Owner can overrule.
- **Scale note:** SC_S ~1.4M SJIS chars (99 scenes); SC_I/SC_Y ~65k each; many repeated segments (dedupe by TM).
- **Graphics note:** the episode summary scroll (mode 9, after each episode) and the OP movie credits are text
  shown as images: check they are in `docs/re/graphics.md`.
