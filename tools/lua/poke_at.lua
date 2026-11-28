-- Recon probe: at frame AT write bytes POKES = { {addr, byte}, ... } into main RAM, once.
-- An addr may be {ptr, offset}: writes at *(u32 *)ptr + offset (e.g. the hub state struct, docs/re/debug.md).
local function u32(m, o) return m[o] + m[o + 1] * 256 + m[o + 2] * 65536 + m[o + 3] * 16777216 end
L.on_frame(function(n)
  if n ~= (AT or 30) then return end
  local m = PCSX.getMemPtr()
  for _, p in ipairs(POKES) do
    local a = p[1]
    if type(a) == "table" then a = u32(m, a[1] & 0x1fffff) + a[2] end
    m[a & 0x1fffff] = p[2]
    L.log(string.format("frame %d: poke %08X = %02X", n, a, p[2]))
  end
end)
