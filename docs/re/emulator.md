# Emulator notes (PCSX-Redux)

## Boot hang: GetlocL after Setloc (verified)

- Symptom: cold boot shows the BIOS, then black forever (frame 800+). Same on PCSX-Redux dev build 760 and the
  newest nightly 854 (2026-11-15), real BIOS or OpenBIOS.
- Cause (verified by logging CD command writes at `0x800C8C8C` and the call site): the game's sector reader at EXE
  `0x80031740` does `CdControl(CdlSetmode, 0x80)`, `CdControl(CdlSetloc, pos)`, then
  `while (!CdControl(CdlGetlocL, 0, res));` (`0x80031780`-`0x8003178C`) before `CdRead`. PCSX-Redux answers
  GetlocL with an error while the drive is paused after a Setloc, so libcd retries forever (`CD timeout` loop at
  `0x800C8CF0`). The first hit is `CdSearchFile("\DATS\OV\OV_LOGO.BIN")` right after the XA file scan.
- The GetlocL result (`$gp+0x950`) is not used afterwards, so `tools/lua/redux_getlocl.lua` nops the retry branch
  `0x8003178C` (`beqz $v0` = `0x1040FFFC`) in RAM. QA-only: the build is not changed. It is the only CdlGetlocL
  (0x10) call in the EXE; overlays not yet checked.
- With the shim: Asmik Ace logo by frame ~1000, title by ~2500, START opens 始めから / 続きから (boot route
  `tools/routes/boot.txt`).
