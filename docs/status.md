# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon in progress. Last build: none.
- **Done:**
  - Step 0: rom.sha1 (3 .bin), pre-commit -> `tools/check.py` (rejects failing tests, verified), guard hook canary blocked, AGENTS.md filled, original disc 1 boots to the title menu with `tools/routes/boot.txt` + `tools/lua/redux_getlocl.lua` (PCSX-Redux GetlocL hang workaround, `docs/re/emulator.md`). Discs unpacked to `work/disc{1,2,3}/tree` (dumpsxiso; `layout.xml` beside).
  - Recon so far: no prior fan patch. All data files identical across discs. MFP/FPK formats (`docs/re/formats.md`), scenario script layout (segment table, SJIS + ASCII commands, per-scene glyph subset; `docs/re/text.md`), list of other text files. `tools/tim.py` + `tools/gfx_sweep.py` for the graphics sweep; first findings in `docs/re/graphics.md`.
- **Next (phase 1, to meet done-when):**
  1. Script commands: list every ASCII command and its argument width across all SC_* scenes (a tokenizer that consumes every segment exactly; unknown = error). Find where choice text lives (sub-entry 0? `Ψ`/`σ` stubs).
  2. Data tables: record layout of MTP/MFP tables (item/weapon/skill names, HEN_DAT, SKILL, PLAN_DAT...), NAME.MFP, SAVELOAD, EXE strings (~105 SJIS runs) and overlays (`DAT/OV/OV_SLG.BIN`, `DATY/OV/*`, `DATS/OV/*`).
  3. Pointers: how the EXE/overlays find scenes (scene id -> SC_* entry) and table strings; any fixed load buffers (script/glyph subset size caps).
  4. Free space: none needed yet (file-based disc; mkpsxiso rebuild can grow files) - confirm the layout can move LBAs (game uses CdSearchFile by name: yes for files seen so far).
  5. Finish the graphics sweep listed in `docs/re/graphics.md` (render with gfx_sweep.py, review sheets read-only in chunks, add every Japanese element as a row). Find the title menu (始めから/続きから) source.
- **Open bugs:** none.
- **Waiting on the user:** keyboard input in the PCSX-Redux window not tested by hand (headless scripted input works). Not blocking.
- **Scale note:** SC_S alone holds ~1.4M Shift-JIS chars of script (99 scenes); SC_I/SC_Y ~60k each. Plan translation batches accordingly.
