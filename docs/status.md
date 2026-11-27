# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool next (phase 1 recon done 2026-11-28). Last build: none.
- **Done:**
  - Step 0: rom.sha1 (3 .bin), pre-commit -> `tools/check.py`, guard hook, AGENTS.md, original disc 1 boots to the
    title menu with `tools/routes/boot.txt` + `tools/lua/redux_getlocl.lua`. Discs unpacked to `work/disc{1,2,3}/tree`.
  - Recon (`docs/re/`): SJIS everywhere; script grammar complete (all 14,827 segments tokenize, `tests/test_recon.py`);
    every text site listed with its format (`text.md`): scripts (u16 offset tables), fixed-width table fields, MSCD
    bytecode strings, EXE `.word` tables, overlay `lui/addiu` (overlay base 0x800ECBC8). All MFP flags decoded.
    Files are loaded by path, so they can grow. Debug-menu fonts exist but their code is stripped (`debug.md`).
  - Graphics survey (`docs/re/graphics.md`): every TIM in every file swept and codex-reviewed (`tools/gfx_review.py`);
    rows for battle cards (CARD.MFP ~230), episode cards (GRP.MFP, EFCEAT 387-461), battle command menu and help
    labels as images (EFCEAT 397-465), newspapers (NEWS_D 184), time/narration cards (BGPIC), opening keywords,
    disc-swap screens, shop/area titles. Non-TIM image files and FMV listed for the tour.
- **Next (phase 2):** debug tool. Debug-menu code is stripped (`docs/re/debug.md`), so build a Lua warp: find the
  RAM scene id the ADV overlay (OV_ADV, base 0x800ECBC8) uses to pick an `SC_*.MFP` entry (watch the read of the
  outer MFP table), set it from `tools/debug/warp.lua`, list scenes in `tools/debug/scenes.txt` (one per episode and
  route, plus battle maps, shop, save screen, ending/credits), shot per entry; then `save.py` for memory-card edits.
- **Open bugs:** none.
- **Waiting on the user:** (not blocking) keyboard input in the PCSX-Redux window not tested by hand (headless
  scripted input works). Default taken: single-kanji skill-effect bursts and mantras (EFCEAT) stay as decorative
  calligraphy, caption-like phrases get redrawn; background scenery signs stay. Owner can overrule.
- **Scale note:** SC_S ~1.4M SJIS chars (99 scenes); SC_I/SC_Y ~65k each; many repeated segments (dedupe by TM).
