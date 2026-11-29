-- poke the battle turn counter *(0x800E3B28) through SEQ, one value every 40 frames, shot just before each change
local function u32(m, o) return m[o] + m[o + 1] * 256 + m[o + 2] * 65536 + m[o + 3] * 16777216 end
L.on_frame(function(n)
  local k = math.floor(n / 40)
  if n % 40 == 0 and SEQ[k] then
    local m = PCSX.getMemPtr()
    m[u32(m, 0xE3B28) & 0x1fffff] = SEQ[k]
  end
  if n % 40 == 39 and SEQ[k] then L.shot(string.format("f%06d", SEQ[k])) end
end)
