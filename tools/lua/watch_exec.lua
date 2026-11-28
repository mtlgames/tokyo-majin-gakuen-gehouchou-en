-- Recon probe (needs emu.py --debugger): log the first hit (frame, ra) of each pc in EXECS (Lua table of addresses).
-- Tells which menu path runs a draw routine (docs/re/debug.md).
for _, a in ipairs(EXECS) do
  local hit = false
  L.on_exec(a, function()
    if hit then return end
    hit = true
    L.log(string.format("%d exec %08X ra=%08X", L.frame, a, PCSX.getRegisters().GPR.n.ra))
  end)
end
