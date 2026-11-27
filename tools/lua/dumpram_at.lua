-- Recon probe: dump 2 MB main RAM to ram_<frame>.bin in --out at the frames listed in DUMP_AT (Lua table).
local at = {}
for _, f in ipairs(DUMP_AT or { 30 }) do at[f] = true end
L.on_frame(function(n) if at[n] then L.dump_ram(string.format("ram_%06d.bin", n)) end end)
