-- Debug warp (QA only, never in the build). Run from a cold boot with tools/lua/redux_getlocl.lua; see scenes.txt.
--   --var "SCENE='ep02_1'" --var "SCENES=[[<abs path>/tools/debug/scenes.txt]]"
--   or --var "BANK=1" --var "ID=311"
-- How it works (docs/re/debug.md): the game state G = *(u32 *)0x800E3BE0 holds bank (+0x10c: 0 SC_S, 1 SC_Y,
-- 2 SC_I), scene id (+0x10e), episode (+0x110) and part (+0x112). New Game writes scene 11 ~30 frames before
-- OV_ADV 0x800EDAF0 reads it to load the SC_* entry, so the warp picks New Game at the title, waits for that
-- write, overwrites the scene id (and bank / episode / part) and holds them until the load. Text advances with R1.
local function u16(m, o) return m[o] + m[o + 1] * 256 end
local function u32(m, o) return u16(m, o) + u16(m, o + 2) * 65536 end
local function w16(m, o, v) m[o] = v & 0xff; m[o + 1] = (v >> 8) & 0xff end

local function lookup(name)
  local f = io.open(SCENES or "tools/debug/scenes.txt", "r")
  if not f then error("scenes.txt not found: pass --var \"SCENES=[[abs path]]\"", 0) end
  for line in f:lines() do
    local n, kind, a, b = line:match("^(%S+)%s+(%S+)%s+(%S+)%s*(%S*)")
    if n == name then f:close(); return kind, tonumber(a), tonumber(b) end
  end
  f:close()
  error("scene not in scenes.txt: " .. tostring(name), 0)
end

local kind, bank, id = "adv", BANK or 0, ID
if SCENE then kind, bank, id = lookup(SCENE) end
if kind ~= "adv" then error("warp kind not supported yet: " .. kind, 0) end
-- SC_S ids are ep*10+part; SC_Y / SC_I ids are 3-4 digits with a 2-digit part (guess: ep*100+part)
local ep, part = math.floor(id / 10), id % 10  -- LuaJIT: no // operator
if bank ~= 0 then ep, part = math.floor(id / 100), id % 100 end

local TITLE_GATE = 2700  -- frames before the title menu takes input (tools/routes/boot.txt)
local HOLD = 120         -- frames to hold the fields after the game's own write (load follows ~30 frames later)
local state, until_ = "boot", 0
L.on_frame(function(n)
  local m = PCSX.getMemPtr()
  local g = u32(m, 0xe3be0)
  local o = (g >= 0x80000000 and g < 0x80200000) and (g & 0x1fffff) or nil
  if not o then return end
  if state == "boot" and n >= TITLE_GATE then
    state = "title"
    w16(m, o + 0x10e, 0)
    L.press("start", 6); L.press("-", 200); L.press("left", 6); L.press("-", 60); L.press("circle", 6)
  elseif state == "title" and u16(m, o + 0x10e) ~= 0 then
    state, until_ = "hold", n + HOLD
    L.log(string.format("warp: game set scene %d at frame %d -> bank %d scene %d", u16(m, o + 0x10e), n, bank, id))
  end
  if state == "hold" then
    w16(m, o + 0x10c, bank); w16(m, o + 0x10e, id); w16(m, o + 0x110, ep); w16(m, o + 0x112, part)
    if n >= until_ then state = "done"; L.log("warp: released at frame " .. n) end
  end
end)
