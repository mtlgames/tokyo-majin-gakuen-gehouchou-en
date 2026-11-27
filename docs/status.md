# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build next (phase 2 debug tool done 2026-11-28, gaps below). Last build: none.
- **Done:**
  - Step 0 and phase 1 (recon, graphics survey): see `docs/re/`.
  - Phase 2 (`docs/re/debug.md`, `tools/debug/`): `warp.lua` kinds adv / mode / save with route=, until=,
    setmode=, card=, disc= options; `scenes.txt` has 799 entries: hub menu and its screens (予定入力 tabs,
    equipment, save, load, config, next episode, locked 寄り道), town (mode 4), OP movie, name entry, ep-1 end
    (movie, save prompt), both endings to their save prompts, all 502 SLG battle ids (save field 0x135E), and all
    277 SC_S / SC_Y / SC_I scenes. `python -X utf8 tools/debug/regen.py` warps them all from a cold boot (12 in
    parallel, ~18 min), asserts mode / scene RAM fields and a non-black screen, writes `work/states/<name>.sstate`
    and `work/qa/regen/<name>/warp.png`: last full run 799/800 ok, the one failure (next_episode, black intro)
    fixed and re-run green. Edited saves (`save.py`, layout `tools/debug/save_layout.txt`) load with no
    corruption message. Cards: `work/saves/ep01_end.mcd`, `ep02_end.mcd` (gitignored; regenerate: warp to 13 /
    23, `until=7`, mash circle with `--sav work/saves/blank.mcd`).
- **Debug-tool gaps (grow the list when a phase needs them):**
  - **s212** stays black from a warp (`dark=1`): segments 0-3 empty, its flow waits on the ep 21 battle
    result. Its text is in the extract anyway; reach it via s211 -> battle once battles can be won headless.
  - **Shops, haiku menu, episode notes** (OV_DTL, `docs/re/debug.md` §Top loop) not reached yet; also no list
    screen opens an item yet (the ep-1 save has nothing to equip). Needed before phase 8: a late-game card
    (stress save) with items, many party members and money, then shop / item-detail entries.
  - Episode summary scroll (mode 9) not seen again; 寄り道 town events need a save where a sign has an event
    (they are the SC_Y / SC_I scenes, already warped directly).
- **Next (phase 3):** identity build: unpack (dumpsxiso trees exist in `work/disc{1,2,3}`) and repack each disc
  with mkpsxiso with no edits; test that each rebuilt .bin is byte-identical to the original.
- **Open bugs:** none.
- **Waiting on the user:** (not blocking) keyboard input in the PCSX-Redux window not tested by hand (headless
  scripted input works). Default taken: single-kanji skill-effect bursts and mantras (EFCEAT) stay as decorative
  calligraphy, caption-like phrases get redrawn; background scenery signs stay. Owner can overrule.
- **Scale note:** SC_S ~1.4M SJIS chars (99 scenes); SC_I/SC_Y ~65k each; many repeated segments (dedupe by TM).
- **Graphics note:** the episode summary scroll (mode 9) and the OP movie credits are text shown as images:
  check they are in `docs/re/graphics.md`. Each battle opens with a title card (place + 勝利条件) and a first-
  battle help box: the 502 battle entries reach them.
