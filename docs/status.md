# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike done, marker build in progress (scenes done; data/MSCD/EXE next). Last build:
  2026-11-28 `python -X utf8 build.py --marker` (scene markers only), s21 warp renders `<S/21/0/1> The quick..`.
- **Done:**
  - Phase 5 so far (`docs/re/font.md`): **font = digraph glyphs** (two Spleen 8x16 letters per 16x16 cell, codes
    from unused kanji, `tools/font.py`), proven in-game. `tools/insert.py` (called by build.py; patched files go to
    `work/patch/`, build layout points mkpsxiso at them, tree stays pristine) rebuilds SC_S/SC_I/SC_Y scenes
    (script + glyph subset) and the scene index copies in `ADVSYS.MFP` (without them a grown scene loads the
    wrong sectors). `--marker [PREFIX..]` (bisect by id prefix), `--qa ID=TEXT`. `mfp.build/rebuild` round-trips
    every flag-1/5 MFP. `tools/debug/shot.py NAME` = warp + page shots into `work/qa/m5/NAME`. Tests:
    `tests/test_insert.py`.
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
- **Next (phase 5, in order):**
  1. Markers for `script/data/` in insert.py: `field` in place (digraphs, 1 byte/letter, pad with the field's
     own `　`/NUL like the original, write only string bytes), `mscd` within `len` slot, `exe` within `max`. Each
     table family has its own glyph pack to regenerate (`DAT/FONT/ALL_ITEM.FPK`, `DATY/FONT/*.FPK`; text.md);
     find which font the EXE/overlay menus draw from (FONT1/FONT2 full fonts? or scene subset: the ADV overlay
     strings like the emotion menu use the scene subset, kept as "extras" now). Check FONT1/2 lookup is by
     search, not by index formula, before putting digraph codes in them.
  2. Boot the full marker build; tour hub/menus/battles (regen entries via `shot.py`); mark non-text `noise`.
  3. Text groups + `docs/boxes.tsv` + `boxes.py` exit 0. Dialogue: 18 glyphs/line in JP = 36 letters, 19 cells
     visible, wait cursor ~cell 18 (font.md). Outliers to measure as their own groups: ~30 lines of 19-26 glyphs
     (e.g. SC_S/13/0/69, 123/50/77, 111/0/0), ~40 pages of 444-496 chars with no `{r}` (episode summary scroll?
     e.g. SC_S/303/26/0: self-wrapping box), SC_S/332/498/0 (3,108 chars: staff roll), SC_S/11/159/27 (150).
  4. Glyph torture line (`--qa` a page with all of `font.CHARSET`), player-name inserts (`pm`/`pn`) and the
     name-entry font (`NAME.MFP` entry 5) for English names: odd-length names leave a half-cell gap.
  5. Measure real buffers (scene script/subset/whole-scene caps in insert.py are the largest originals).
- **Open bugs:** none.
- **Waiting on the user:** (not blocking) keyboard input in the PCSX-Redux window not tested by hand (headless
  scripted input works). Default taken: single-kanji skill-effect bursts and mantras (EFCEAT) stay as decorative
  calligraphy, caption-like phrases get redrawn; background scenery signs stay. Owner can overrule.
- **Scale note:** SC_S ~1.4M SJIS chars (99 scenes); SC_I/SC_Y ~65k each; many repeated segments (dedupe by TM).
- **Graphics note:** the episode summary scroll (mode 9) and the OP movie credits are text shown as images:
  check they are in `docs/re/graphics.md`. Each battle opens with a title card (place + 勝利条件) and a first-
  battle help box: the 502 battle entries reach them.
