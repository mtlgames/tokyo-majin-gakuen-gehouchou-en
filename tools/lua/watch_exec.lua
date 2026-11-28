-- Recon probe (needs emu.py --debugger): log the first hit (frame, ra) of each pc in EXECS (Lua table of addresses).
-- Tells which menu path runs a draw routine (docs/re/debug.md). DISTINCT=1: log every new (pc, ra) pair instead,
-- with a0/a1 (who calls a shared helper, e.g. the record lookup 0x80031FBC).
for _, a in ipairs(EXECS) do
  local seen = {}
  L.on_exec(a, function()
    local r = PCSX.getRegisters().GPR.n
    local key = DISTINCT and r.ra or 0
    if seen[key] then return end
    seen[key] = true
    L.log(string.format("%d exec %08X ra=%08X a0=%08X a1=%08X", L.frame, a, r.ra, r.a0, r.a1))
  end)
end
