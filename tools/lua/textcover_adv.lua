-- Text coverage probe for ADV scenes: logs "TEXT <hex>" once per scenario segment the VM starts. OV_ADV
-- 0x800F9ED8(a0 = segment) returns table + u16[seg] * 4 (table = ctx+0x90, ctx = *(u32 *)0x80103B04) and both
-- callers store it at ctx+0xbc (docs/re/debug.md). Polled each frame (no --debugger: an exec hook forces the slow
-- interpreter); a pointer that matches a segment start of the table is logged. Bank and scene id come from
-- G = *(u32 *)0x800E3BE0 (+0x10c, +0x10e). Key = bank << 24 | scene << 12 | segment (tools/cover.py writes the
-- matching work/qa/cover/strings.tsv). Other overlays load at the same base: check OV_ADV's code words first.
-- STOP=1: end the run once no new segment has started for IDLE frames (default 9000) after the first one.
-- SHIFT=K (segment warp): when the scene's table first appears, rotate its n segment starts by K (u16[i] =
-- orig[(i + K) % n]), so the flow program's segment i plays segment i + K; logged keys undo the rotation.
local seen, last, out, any, cnt, idle_from = {}, -1, -1, false, 0, 0
local shifted, nseg = nil, 0
local function u16(m, a) a = a & 0x1fffff; return m[a] + m[a + 1] * 256 end
local function u32(m, a) return u16(m, a) + u16(m, a + 2) * 65536 end
L.on_frame(function(n)
  local m = PCSX.getMemPtr()
  local g = u32(m, 0x800E3BE0)
  if g < 0x80000000 or g >= 0x80200000 then return end
  if u32(m, 0x800F9ED8) == 0x3C028010 and u32(m, 0x800F9EDC) == 0x8C423B04 then
    local ctx = u32(m, 0x80103B04)
    if ctx >= 0x80000000 and ctx < 0x80200000 then
      -- the read pointer stops just past the segment's `_`, which is the next segment's start when `_` ends a
      -- 4-byte word: so a pointer alone can't tell; the flow VM passes ctx+0xa6 as the segment (0 at scene start)
      local p, t, seg = u32(m, ctx + 0xbc), u32(m, ctx + 0x90), u16(m, ctx + 0xa6)
      if SHIFT and SHIFT > 0 and shifted ~= t and t >= 0x80000000 and t < 0x80200000 and u16(m, t) > 0 then
        shifted, nseg = t, u16(m, t) * 2
        local o = {}
        for i = 0, nseg - 1 do o[i] = u16(m, t + 2 * i) end
        for i = 0, nseg - 1 do
          local v, a = o[(i + SHIFT) % nseg], (t + 2 * i) & 0x1fffff
          m[a], m[a + 1] = v & 0xff, v >> 8
        end
        L.log(string.format("cover: shifted %d segments by %d at frame %d (seg %d, p %X)", nseg, SHIFT, n, seg, p))
      end
      local now = p * 4096 + seg
      if now ~= last and t >= 0x80000000 and t < 0x80200000 and seg < (shifted == t and nseg or u16(m, t) * 2) then
        last = now
        if t + u16(m, t + 2 * seg) * 4 ~= p then seg = nil end
        if seg and shifted == t then seg = (seg + SHIFT) % nseg end
        if seg then
          local key = (m[(g & 0x1fffff) + 0x10c] << 24) | (u16(m, g + 0x10e) << 12) | (seg & 0xfff)
          if not seen[key] then seen[key] = true; any = true; cnt = cnt + 1; L.log(string.format("TEXT %X", key)) end
        end
      end
    end
  end
  if STOP and any then
    -- the hub runs in mode 2 like ADV, so a mode test never fires: stop once no new segment came for IDLE frames
    if out ~= cnt then out = cnt; idle_from = n end
    if n - idle_from >= (IDLE or 9000) then L.log("cover: no new segment since frame " .. idle_from); L.finish(0) end
  end
end)
