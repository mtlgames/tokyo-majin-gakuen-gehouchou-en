-- Recon probe: dump VRAM (1024x512 16-bit) to vram_<frame>.vram.bin in --out at the frames in VRAM_AT (Lua table);
-- view with tools/vram_png.py. Finds text drawn into an off-screen texture (e.g. the 探索 result, docs/status.md).
local at = {}
for _, f in ipairs(VRAM_AT or { 30 }) do at[f] = true end
L.on_frame(function(n) if at[n] then L.dump_ppu(string.format("vram_%06d", n)) end end)
