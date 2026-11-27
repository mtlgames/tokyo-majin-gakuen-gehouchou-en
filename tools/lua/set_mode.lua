-- Recon probe: replace the next game mode the game switches to with MODE (G+0x100, G = *(u32 *)0x800E3BE0).
-- A mode function runs its own loop and only returns to the dispatcher (EXE 0x80045630) when it sets a new mode,
-- so a write while a mode runs is ignored; this waits for the game's own change, then overwrites it once.
-- Use from work/states/title.sstate with a New Game route (left, circle). docs/re/debug.md.
local function u16(m, o) return m[o] + m[o + 1] * 256 end
local first
L.on_frame(function(n)
  if n < 10 then return end
  local m = PCSX.getMemPtr()
  local o = (u16(m, 0xe3be0) + u16(m, 0xe3be2) * 65536) & 0x1fffff
  local mode = u16(m, o + 0x100)
  if not first then first = mode
  elseif first ~= -1 and mode ~= first then
    m[o + 0x100] = MODE & 0xff; m[o + 0x101] = 0
    L.log(string.format("frame %d: game picked mode %d -> set %d", n, mode, MODE))
    first = -1
  end
end)
