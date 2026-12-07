-- Recon probe (needs emu.py --debugger): log every call of the text-draw routine 0x8003557C (a0 slot, a1 string,
-- a2 x, a3 y, [sp+0x10..] extra args) from frame FROM (default 0), first MAX (default 60) calls, with ra and the
-- string's first 32 bytes in hex. Finds which screen draws which table line where (VWF spike, docs/re/font.md).
local n = 0
L.on_exec(0x8003557C, function()
  if L.frame < (FROM or 0) or n >= (MAX or 60) then return end
  n = n + 1
  local r = PCSX.getRegisters().GPR.n
  local m = PCSX.getMemPtr()
  local function u32(a) a = a & 0x1fffff; return m[a] + m[a + 1] * 256 + m[a + 2] * 65536 + m[a + 3] * 16777216 end
  local hex = {}
  for i = 0, 31 do hex[#hex + 1] = string.format("%02x", m[(r.a1 + i) & 0x1fffff]) end
  L.log(string.format("%d text ra=%08X slot=%X s=%08X x=%d y=%d sp10=%X sp14=%X sp18=%X sp1c=%X %s", L.frame, r.ra,
    r.a0, r.a1, r.a2, r.a3, u32(r.sp + 0x10), u32(r.sp + 0x14), u32(r.sp + 0x18), u32(r.sp + 0x1c), table.concat(hex)))
end)
