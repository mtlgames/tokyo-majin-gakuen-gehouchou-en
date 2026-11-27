-- Recon probe (needs emu.py --debugger): log every file read with its caller ($ra). EXE 0x8003120C =
-- read(path, byte offset, byte size, dest) (sprintf + CdSearchFile, then the sector reader 0x800316E8);
-- 0x80031804 = read_whole(CdlFILE *, dest) (CdlFILE: pos, size, name[16]). See docs/re/debug.md.
local function cstr(a)
  local m, o, t = PCSX.getMemPtr(), a & 0x1fffff, {}
  for i = 0, 63 do local b = m[o + i]; if b == 0 then break end; t[#t + 1] = string.char(b) end
  return table.concat(t)
end
local function u32(a)
  local m, o = PCSX.getMemPtr(), a & 0x1fffff
  return m[o] + m[o + 1] * 256 + m[o + 2] * 65536 + m[o + 3] * 16777216
end
L.on_exec(0x8003120c, function()
  local r = PCSX.getRegisters().GPR.n
  L.log(string.format("%d read %s off=%X size=%X dest=%08X ra=%08X", L.frame, cstr(r.a0), r.a1, r.a2, r.a3, r.ra))
end)
-- 0x80031DF0 = read_entry(path, MFP header, entry id or index, dest)
L.on_exec(0x80031df0, function()
  local r = PCSX.getRegisters().GPR.n
  L.log(string.format("%d entry %s hdr=%08X id=%d dest=%08X ra=%08X", L.frame, cstr(r.a0), r.a1, r.a2, r.a3, r.ra))
end)
L.on_exec(0x80031804, function()
  local r = PCSX.getRegisters().GPR.n
  L.log(string.format("%d readall %s size=%X dest=%08X ra=%08X", L.frame, cstr(r.a0 + 8), u32(r.a0 + 4), r.a1, r.ra))
end)
