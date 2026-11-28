-- Probe (needs emu.py --debugger): battle init 0x8002E688 loads a SIKI_SCR entry for each unit whose byte +0x272
-- (equipped shikigami id, unit stride 0x348) is set; at the loop's test (0x8002E6E4, $s0 = that byte) give unit
-- UNIT (default 0) shikigami SIKI (default 1) so the battle has one (siki_scr.mscd screens, docs/re/debug.md).
local unit, done = 0, false
L.on_exec(0x8002E6E4, function()
  if done then return end
  if unit == (UNIT or 0) then
    local s0 = PCSX.getRegisters().GPR.n.s0
    local m = PCSX.getMemPtr()
    L.log(string.format("%d unit %d +0x272 at %08X was %d -> %d", L.frame, unit, s0, m[s0 & 0x1fffff], SIKI or 1))
    m[s0 & 0x1fffff] = SIKI or 1
    done = true
  end
  unit = unit + 1
end)
