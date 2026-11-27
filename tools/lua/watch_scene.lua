-- Recon probe: log the scene fields of the game state G = *(u32 *)0x800E3BE0 whenever they change.
-- G+0x100 mode (index into the EXE mode table 0x80011654, dispatcher 0x80045630), G+0x10c bank (0 SC_S, 1 SC_Y, 2 SC_I), +0x10e scene id, +0x110 episode, +0x112 part (docs/re/debug.md).
local function u16(m, o) return m[o] + m[o + 1] * 256 end
local function u32(m, o) return u16(m, o) + u16(m, o + 2) * 65536 end
local last = ""
L.on_frame(function(n)
  local m = PCSX.getMemPtr()
  local g = u32(m, 0xe3be0)
  local s = string.format("G=%08X", g)
  if g >= 0x80000000 and g < 0x80200000 then
    local o = g & 0x1fffff
    s = s .. string.format(" mode=%d bank=%d scene=%d ep=%d part=%d", u16(m, o + 0x100), u16(m, o + 0x10c),
                           u16(m, o + 0x10e), u16(m, o + 0x110), u16(m, o + 0x112))
  end
  if s ~= last then L.log(n .. " " .. s); last = s end
end)
