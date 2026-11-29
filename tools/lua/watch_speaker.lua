-- Probe: log the ADV speaker id (*(0x80103B04) + 0x185E, set by the 【name】 lookup in ADVSYS entry 0, D15) each
-- time it changes. Compare an original run with a build run to check the rebuilt speaker table.
local last
L.on_frame(function(n)
  local m = PCSX.getMemPtr()
  local function u32(a) a = a & 0x1fffff; return m[a] + m[a + 1] * 256 + m[a + 2] * 65536 + m[a + 3] * 16777216 end
  local ctx = u32(0x80103B04)
  if ctx < 0x80000000 or ctx >= 0x80200000 then return end
  local a = (ctx + 0x185E) & 0x1fffff
  local v = m[a] + m[a + 1] * 256
  if v ~= last then L.log(string.format("%d speaker %d", n, v)); last = v end
end)
