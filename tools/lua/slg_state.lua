-- Probe (needs emu.py --debugger): OV_SLG unit-action state machine (func 0x800EFDF4, state byte s3+1, jump table
-- 0x800ECE28, 34 cases). Logs every state change; at the first dispatch on or after frame AT, writes STATE (if set)
-- into s3+1, so a case runs out of order (case 0x15 = 0x800F24C0 runs the shikigami trigger check 0x8002E794 when
-- *(0x800E3B28)+1 == 1, s3[0] ~= 3, s3[2] == 0; docs/re/debug.md). Overlay base 0x800ECBC8 (OV_SLG loaded).
local last, done = -1, false
L.on_exec(0x800EFE54, function()
  local r = PCSX.getRegisters().GPR.n
  local m = PCSX.getMemPtr()
  local s3 = r.s3 & 0x1fffff
  if STATE and not done and L.frame >= (AT or 0) then
    done = true
    L.log(string.format("%d force s3=%08X state %02X -> %02X (s3[0]=%d s3[2]=%d)", L.frame, r.s3, m[s3 + 1], STATE,
      m[s3], m[s3 + 2]))
    m[s3 + 1] = STATE
    if S3_2 then m[s3 + 2] = S3_2 end
  end
  if m[s3 + 1] ~= last then
    last = m[s3 + 1]
    L.log(string.format("%d state %02X s3=%08X s3[0]=%d s3[2]=%d", L.frame, last, r.s3, m[s3], m[s3 + 2]))
  end
end)
