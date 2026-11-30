-- Debug warp (QA only, never in the build). Run from a cold boot with tools/lua/redux_getlocl.lua; see scenes.txt.
--   --var "SCENE='s21'" --var "SCENES=[[<abs path>/tools/debug/scenes.txt]]"   (or --var "BANK=1" --var "ID=311")
--   kind `save` also needs emu.py --sav <card> (tools/debug/regen.py passes it). Text advances with R1.
-- Optional: --var "STATE=[[<abs>.sstate]]" saves a state once the warp's RAM check passes, QUIT=1 then exits.
-- How it works (docs/re/debug.md): game state G = *(u32 *)0x800E3BE0: mode (+0x100), bank (+0x10c: 0 SC_S,
-- 1 SC_Y, 2 SC_I), scene id (+0x10e), episode (+0x110), part (+0x112).
--   adv BANK ID  New Game, then overwrite the scene id the game writes ~30 frames before OV_ADV loads it.
--   mode M       New Game, then replace the next mode the game switches to with M (25 opening).
--   save M       Continue from the card's slot-1 file (lands in mode 2 hub, 4 town or 0 battle), expect mode M.
-- Options (key=value, any kind): route=TAPS played after landing, before the check (see play());
-- until=M then taps R1+circle until the game reaches mode M (after=N frames before the shot, default 60);
-- name=HEX (adv kind: 8 SJIS bytes written as surname and given name at release, stress case);
-- hub=S (save kind, hub landing) sets the OV_DTL hub state byte to S before the route (0x11 = 寄り道 menu);
-- dark=1 accepts a screen that stays black (known gaps only, see scenes.txt); card=/disc= are read by regen.py (card to boot with, disc 1-3); ep=/part= (mode kind) set G+0x110/0x112.
-- Every kind logs "warp: ok" only after the RAM check passes; tools/debug/regen.py asserts on it.
local function u16(m, o) return m[o] + m[o + 1] * 256 end
local function u32(m, o) return u16(m, o) + u16(m, o + 2) * 65536 end
local function w16(m, o, v) m[o] = v & 0xff; m[o + 1] = (v >> 8) & 0xff end

local function lookup(name)
  local f = io.open(SCENES or "tools/debug/scenes.txt", "r")
  if not f then error("scenes.txt not found: pass --var \"SCENES=[[abs path]]\"", 0) end
  for line in f:lines() do
    local n, kind, rest = line:match("^(%S+)%s+(%S+)%s*(.*)$")
    if n == name and n:sub(1, 1) ~= "#" then
      f:close()
      local a, o = {}, {}
      for w in rest:gmatch("%S+") do
        local k, v = w:match("^(%w+)=(.*)$")
        if k then o[k] = v else a[#a + 1] = w end
      end
      return kind, a, o
    end
  end
  f:close()
  error("scene not in scenes.txt: " .. tostring(name), 0)
end

local kind, args, opt = "adv", { tostring(BANK or 0), tostring(ID) }, {}
if SCENE then kind, args, opt = lookup(SCENE) end

-- Route: comma-separated taps; "key" or "key*N" (press 6 frames, release 30), "wN" waits N frames.
local function play(route)
  for tok in (route or ""):gmatch("[^,]+") do
    local w = tok:match("^w(%d+)$")
    if w then L.press("-", tonumber(w))
    else
      local key, n = tok:match("^([%w+]+)%*?(%d*)$")
      if not key then error("bad route token: " .. tok, 0) end
      for _ = 1, tonumber(n) or 1 do L.press(key, 6); L.press("-", 30) end
    end
  end
end

local TITLE_GATE = 2700  -- frames before the title menu takes input (tools/routes/boot.txt); mode must be 13 too
local HOLD = 120         -- adv: frames to hold the fields after the game's own write (load follows ~30 frames later)
local SETTLE = 300       -- frames after the warp lands before the RAM check and shot
local bank, id, want_mode, ep, part
if kind == "adv" then
  bank, id = tonumber(args[1]), tonumber(args[2])
  -- SC_S ids are ep*10+part; SC_Y / SC_I ids are 3-4 digits with a 2-digit part (guess: ep*100+part)
  ep, part = math.floor(id / 10), id % 10  -- LuaJIT: no // operator
  if bank ~= 0 then ep, part = math.floor(id / 100), id % 100 end
  want_mode = 2
elseif kind == "mode" or kind == "save" then want_mode = tonumber(args[1])
else error("unknown warp kind: " .. kind, 0) end
if not want_mode then error("scene line needs a numeric mode: " .. tostring(SCENE), 0) end

-- true when the screen has at least a little non-dark content (sampled bytes of the framebuffer shot)
local function visible()
  local d = PCSX.GPU.takeScreenShot().data
  local s = tostring(d)
  local lit, step = 0, math.max(1, math.floor(#s / 4000))
  for i = 1, #s, step do if s:byte(i) > 48 then lit = lit + 1 end end
  return lit > 40
end

local state, at, last_mode, mash_at, seen6, from_mode = "boot", 0, -1, 0, false, -1
local function landed(n, wait) state, at = "land", n + wait end
L.on_frame(function(n)
  local m = PCSX.getMemPtr()
  local g = u32(m, 0xe3be0)
  local o = (g >= 0x80000000 and g < 0x80200000) and (g & 0x1fffff) or nil
  if not o then return end
  local mode = u16(m, o + 0x100)
  if mode ~= last_mode then L.log(string.format("warp: frame %d mode %d", n, mode)); last_mode = mode end
  if state == "boot" and n >= TITLE_GATE and mode == 13 then
    if kind == "save" then
      state = "continue"
      L.press("start", 6); L.press("-", 200); L.press("right", 6); L.press("-", 60); L.press("circle", 6)
    else
      state = "newgame"
      w16(m, o + 0x10e, 0)
      L.press("start", 6); L.press("-", 200); L.press("left", 6); L.press("-", 60); L.press("circle", 6)
    end
  elseif state == "newgame" and kind == "adv" and u16(m, o + 0x10e) ~= 0 then
    state, at = "hold", n + HOLD
    L.log(string.format("warp: game set scene %d at frame %d -> bank %d scene %d", u16(m, o + 0x10e), n, bank, id))
  elseif state == "newgame" and kind == "mode" and mode ~= 13 then
    w16(m, o + 0x100, want_mode)
    if opt.ep then w16(m, o + 0x110, tonumber(opt.ep)); w16(m, o + 0x112, tonumber(opt.part or 1)) end
    L.log(string.format("warp: game picked mode %d at frame %d -> %d", mode, n, want_mode))
    landed(n, 0)
  elseif state == "continue" then
    -- load screen (mode 6): circle on slot 1, then on the file; it goes 6 -> 11 -> 2 (hub), 4 (town) or 0 (SLG)
    if mode == 6 then
      seen6 = true
      if L.route_done() and n >= mash_at then L.press("circle", 6); mash_at = n + 60 end
    end
    -- the file card stays up 500-850 frames after the mode changes
    -- `save 11` entries (disc-swap prompt) land on the file-card mode itself
    if seen6 and (mode ~= 6 and mode ~= 11 or want_mode == 11 and mode == 11) then landed(n, 1000) end
  end
  if state == "hold" then
    w16(m, o + 0x10c, bank); w16(m, o + 0x10e, id); w16(m, o + 0x110, ep); w16(m, o + 0x112, part)
    if n >= at then
      landed(n, 0); L.log("warp: released at frame " .. n)
      -- name=HEX (8 SJIS bytes): stress case, surname and given name (save block +0x110 / +0x126, RAM 0x801FCCDC)
      if opt.name then
        for i = 0, 7 do
          local b = tonumber(opt.name:sub(i * 2 + 1, i * 2 + 2), 16)
          m[0x1FCDEC + i] = b; m[0x1FCE02 + i] = b
        end
      end
    end
  end
  if state == "land" and n >= at then
    -- hub=S: the between-episode hub is OV_DTL; its state byte *(*(u32 *)0x8010B8B8) picks the screen (0x11 寄り道)
    if opt.hub then
      local s = u32(m, 0x10b8b8)
      m[s & 0x1fffff] = tonumber(opt.hub)
      L.log(string.format("warp: hub state %08X = %s at frame %d", s, opt.hub, n))
      L.press("-", 120)
    end
    state, from_mode = "route", mode; play(opt.route)
  end
  -- setmode=M: the route ends on a menu action that switches mode (e.g. hub 記録 -> 7); replace that mode with M
  if (state == "setmode" or state == "route" and opt.setmode) and mode ~= from_mode then
    w16(m, o + 0x100, tonumber(opt.setmode))
    L.log(string.format("warp: game picked mode %d at frame %d -> %s", mode, n, opt.setmode))
    state, at = "settle_route", n + SETTLE
  elseif state == "setmode" and n >= at then L.fail("warp: FAILED " .. tostring(SCENE) .. ": no mode change to replace")
  end
  if state == "route" and L.route_done() then
    if opt.setmode then state, at = "setmode", n + 3000
    elseif opt["until"] then state, at = "until", n + 60000 else state, at = "settle", n + SETTLE end
  end
  -- until=M: play on (R1 + circle taps, the first choice each time) until the game reaches mode M
  if state == "until" then
    if mode == tonumber(opt["until"]) then state, at = "settle", n + (tonumber(opt.after) or 60)
    elseif n >= at then L.fail("warp: FAILED " .. tostring(SCENE) .. ": mode " .. opt["until"] .. " not reached")
    elseif L.route_done() and n % 30 == 0 then L.press("r1+circle", 6) end
  end
  if state == "settle_route" and L.route_done() then state = "settle" end  -- setmode fired mid-route
  if state == "settle" and n >= at then state, at = "picture", n + 2400 end
  -- many scenes open on a long black fade or wait for R1: tap R1 until the screen shows something (or give up)
  if state == "picture" and n % 20 == 0 then
    if not visible() then
      if n >= at and not opt.dark then L.fail("warp: FAILED " .. tostring(SCENE) .. ": screen stayed black") end
      if n < at then
        if L.route_done() then L.press("r1", 6) end
        return
      end
    end
    state, at = "shoot", n + 90  -- let the fade-in finish
  end
  if state == "shoot" and n >= at then
    state = "done"
    local ok = mode == (tonumber(opt.setmode) or tonumber(opt["until"]) or want_mode)
    if kind == "adv" and not opt["until"] then ok = ok and u16(m, o + 0x10c) == bank and u16(m, o + 0x10e) == id end
    if not ok then
      L.fail(string.format("warp: FAILED %s: mode %d (want %d), bank %d scene %d", tostring(SCENE), mode,
        want_mode, u16(m, o + 0x10c), u16(m, o + 0x10e)))
      return
    end
    L.log(string.format("warp: ok %s at frame %d (mode %d)", tostring(SCENE), n, mode))
    L.shot("warp.png")
    if STATE then L.save_state(STATE) end
    if QUIT then L.finish(0) end
  end
end)
