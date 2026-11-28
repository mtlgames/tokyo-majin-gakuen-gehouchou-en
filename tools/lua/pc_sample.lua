-- Recon probe: log pc / ra every EVERY frames from frame FROM (vars), to find where a hang loops.
local every, from = EVERY or 60, FROM or 0
L.on_frame(function(n)
  if n >= from and n % every == 0 then
    local r = PCSX.getRegisters()
    L.log(string.format("%d pc=%08X ra=%08X sp=%08X v0=%08X a0=%08X", n, r.pc, r.GPR.n.ra, r.GPR.n.sp, r.GPR.n.v0, r.GPR.n.a0))
  end
end)
