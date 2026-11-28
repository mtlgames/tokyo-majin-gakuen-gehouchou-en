-- Recon probe: every EVERY frames (default 30) log the bytes at PEEKS = { addr | {ptr, offset}, ... } when any
-- changed. {ptr, offset} reads *(u32 *)ptr + offset (e.g. the hub unit page *(0x800E3C3C)+0x6C, docs/re/debug.md).
local function u32(m, o) return m[o] + m[o + 1] * 256 + m[o + 2] * 65536 + m[o + 3] * 16777216 end
local last = ""
L.on_frame(function(n)
  if n % (EVERY or 30) ~= 0 then return end
  local m = PCSX.getMemPtr()
  local out = {}
  for _, p in ipairs(PEEKS) do
    local a = p
    if type(a) == "table" then a = u32(m, a[1] & 0x1fffff) + a[2] end
    out[#out + 1] = string.format("%08X=%02X", a, m[a & 0x1fffff])
  end
  local s = table.concat(out, " ")
  if s ~= last then L.log(string.format("%d peek %s", n, s)); last = s end
end)
