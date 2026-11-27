# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build next (phase 4 extract done 2026-11-28). Last build: 2026-11-28,
  unedited repack, sha1 = originals (disc1 df3648f9..., disc2 13d234ed..., disc3 6fd39a1a...), smoke ok.
- **Done:**
  - Step 0 and phase 1 (recon, graphics survey): see `docs/re/`.
  - Phase 4 (`docs/re/extract.md`): `tools/extract.py` -> `script/scenes/<bank>/<scene>.json` (277 scenes,
    83,123 pages split at `c`, 52,702 unique; commands as `{cmd}`) and `script/data/<file>.json` (47 files,
    copies grouped: 36,710 table fields, 20,125 MSCD strings, 376 EXE/overlay strings with addr + code refs, 335
    marked noise). Codec `tbl/jp.tbl` (`tools/mktbl.py`) through `tools/tbl.py`. `tests/test_extract.py`: every
    scene block rebuilds byte-exact, every string re-encodes to its bytes, every text run on the disc is inside an
    extracted string or a `script/nontext.tsv` file (sound/anim/map/fonts, re-checked for text). Gate misses:
    single-char unpadded strings, code-built text, NUL-terminated noise still typed `field`.
  - Phase 3: `build.py` unpacks each disc once (dumpsxiso -> `work/disc<N>/tree` + `layout.xml`) and repacks
    with mkpsxiso 2.30 into `build/`. `build.py --identity` repacks unedited into `work/identity/`, checks SHA-1
    against `rom.sha1`, deletes the images; `tests/test_identity.py` runs it (~8 s, skips without rom/): all 3
    discs byte-identical. build.py packs the pristine tree directly: once files get edited it needs a staging
    copy (don't write edits into `work/disc<N>/tree`).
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
- **Next (phase 5):** engine spike + marker build: font/VWF decision (16x16 2bpp FPK glyphs, per-scene glyph
  subsets in scene entry 2 to regenerate), insert `[id]` markers (scene pages + data fields in place, MSCD within
  padded slot, EXE within `max`), boot, find the non-text strings (mark `noise`) and the Japanese that stays
  (single-char strings, code-built text), measure every text group's box (`docs/boxes.tsv`, `boxes.py` exit 0).
  Read first: `docs/re/extract.md` §Known gaps, `docs/re/text.md` §Free space (scene buffer sizes unknown).
- **Open bugs:** none.
- **Waiting on the user:** (not blocking) keyboard input in the PCSX-Redux window not tested by hand (headless
  scripted input works). Default taken: single-kanji skill-effect bursts and mantras (EFCEAT) stay as decorative
  calligraphy, caption-like phrases get redrawn; background scenery signs stay. Owner can overrule.
- **Scale note:** SC_S ~1.4M SJIS chars (99 scenes); SC_I/SC_Y ~65k each; many repeated segments (dedupe by TM).
- **Graphics note:** the episode summary scroll (mode 9) and the OP movie credits are text shown as images:
  check they are in `docs/re/graphics.md`. Each battle opens with a title card (place + 勝利条件) and a first-
  battle help box: the 502 battle entries reach them.
