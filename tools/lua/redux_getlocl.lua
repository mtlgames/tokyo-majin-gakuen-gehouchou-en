-- QA-only emulator shim, never part of the build. Pass to emu.py/play.py with --script on every run.
-- The game's sector reader (EXE 0x80031778) does Setmode, Setloc, then `while (!CdControl(CdlGetlocL))` before
-- CdRead. PCSX-Redux answers GetlocL with an error while the drive is paused after a Setloc (real hardware
-- returns the last header), so boot hangs on black at the first file read after the XA scan. The result is
-- unused, so the shim turns the retry branch into a nop in RAM once the EXE is loaded. See docs/re/emulator.md.
local SITES = { { 0x8003178c, 0x1040fffc } }  -- beqz $v0, 0x80031780 -> nop
local function rd(m, o) return m[o] + m[o + 1] * 256 + m[o + 2] * 65536 + m[o + 3] * 16777216 end
L.on_frame(function(n)
  local m = PCSX.getMemPtr()
  local hit = false
  for _, s in ipairs(SITES) do
    local o = s[1] & 0x1fffff
    if rd(m, o) == s[2] then m[o], m[o + 1], m[o + 2], m[o + 3] = 0, 0, 0, 0; hit = true end
  end
  if hit then pcall(PCSX.invalidateCache) end
end)
