# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- references/emulator-qa.md (PCSX-Redux): some libcd games loop `while(!CdControl(CdlGetlocL))` after Setloc; Redux errors GetlocL while paused and boot hangs black after the BIOS (CD timeout loop). Find the call (log writes to 0x1F801801 with the command in the store's register) and nop the retry branch in RAM from a Lua `on_frame` shim passed with `--script` on every run.
- references/emulator-qa.md: `emu.py --sheet` drops frames identical to the previous one, so an all-black run gives a one-tile sheet; check per-frame `getextrema()` before concluding.
