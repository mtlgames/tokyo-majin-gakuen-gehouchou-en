-- Recon probe (needs emu.py --debugger): log the pc/ra of reads in [LO, HI] (vars), first MAX (default 40)
-- distinct pcs, with the frame and address. Tells whether a table is ever read (dead-data checks, D13).
local seen, n = {}, 0
L.on_read(LO, HI, function(addr)
  local r = PCSX.getRegisters()
  local pc = r.pc
  if seen[pc] or n >= (MAX or 40) then return end
  seen[pc] = true; n = n + 1
  L.log(string.format("%d read %08X pc=%08X ra=%08X", L.frame, addr, pc, r.GPR.n.ra))
end)
