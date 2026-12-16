-- Aliskanlik Defteri: gunluk aliskanliklari isaretle, seriyi say
local view = 'mini'
local zSet = false
local slots = {}      -- slots[s] = name ('' = empty)
local done = {}       -- done[s]['YYYY-MM-DD'] = how many times that day
local goal = {}       -- goal[s] = daily target (1 = a simple tick)
local rows = {}       -- visible rows: rows[r] = slot index
counters = {}         -- counters[r] = true when row r counts towards a goal
local loaded = false
local lastDay = -1
local armed = nil
local armedAt = 0
local status = ''
local chal = {}       -- 21-day goals: {name=, start='YYYY-MM-DD', days={[1..21]=true}}
local chArm = nil     -- {c=, kind='re'|'del', at=}
MAXC = 3

MAXS = 6
SLOTCOL_P = {'236,150,143', '84,178,232', '96,196,150', '176,104,196', '242,196,72', '240,140,190'}
-- Sade (Grafit) aliskanlik renkleri: acik ve koyu mod
SLOTCOL_SA = {'224,98,61', '47,134,214', '30,158,102', '126,92,196', '201,142,10', '208,81,127'}
SLOTCOL_SK = {'255,138,101', '100,181,246', '94,224,160', '179,157,219', '255,213,79', '244,143,177'}
function slotcol()
  if SKIN:GetVariable('Style') ~= 'sade' then return SLOTCOL_P end
  return SKIN:GetVariable('Mode') == 'koyu' and SLOTCOL_SK or SLOTCOL_SA
end

THEMES = {'pembe','mavi','yesil','sari','lila'}
-- Tasarim (pastel / sade) x mod (acik / koyu) x renk: build.py bu tabloyu tools/tema.py'den doldurur
-- @PALETTES@

local function V(name) return SKIN:GetVariable(name) or '' end

-- ---------- files on any Windows user name ----------
-- Lua's io.open gets the path as UTF-8, but Windows reads it in the old ANSI code page,
-- so with a user name like "Çağla" or "Gülşen" nothing could be saved and the colour
-- never changed. Try the path in the Turkish and Western code pages too, and if that
-- still fails keep the small data files in Variables.inc with Rainmeter's own writer,
-- which handles every path.
local rawOpen = io.open
local TR = {[0x11E] = 0xD0, [0x11F] = 0xF0, [0x130] = 0xDD, [0x131] = 0xFD, [0x15E] = 0xDE, [0x15F] = 0xFE}
local function toCp(s, turkish)
  local out, i = {}, 1
  while i <= #s do
    local c = s:byte(i)
    local cp, n
    if c < 0x80 then cp, n = c, 1
    elseif c >= 0xC2 and c < 0xE0 and i < #s then cp, n = (c - 0xC0) * 64 + (s:byte(i + 1) - 0x80), 2
    else return nil end
    if cp < 0x80 or (cp >= 0xA0 and cp <= 0xFF and not (turkish and (cp == 0xD0 or cp == 0xDD or cp == 0xDE or cp == 0xF0 or cp == 0xFD or cp == 0xFE))) then
      out[#out + 1] = string.char(cp)
    elseif turkish and TR[cp] then
      out[#out + 1] = string.char(TR[cp])
    else
      return nil
    end
    i = i + n
  end
  return table.concat(out)
end
-- only these small files may fall back into Variables.inc (never logs)
local KV_FILES = {'%-aliskanliklar%.txt$', '%-tema%.txt$'}
local function kvKey(path) return 'KV_' .. ((path:match('[^\\/]+$') or path):gsub('[^%w]', '_')) end
local function kvEnc(t) return (t:gsub('[%%#%[%]"\r\n]', function(ch) return string.format('%%%02X', ch:byte()) end)) end
local function kvDec(t) return (t:gsub('%%(%x%x)', function(h) return string.char(tonumber(h, 16)) end)) end
function io.open(path, mode)
  mode = mode or 'r'
  local f = rawOpen(path, mode)
  if f then return f end
  if path:find('[\128-\255]') then
    for _, turkish in ipairs({true, false}) do
      local p = toCp(path, turkish)
      if p then
        f = rawOpen(p, mode)
        if f then return f end
      end
    end
  end
  local keep = false
  for _, pat in ipairs(KV_FILES) do if path:find(pat) then keep = true end end
  if not keep then return nil end
  local key = kvKey(path)
  local m = mode:sub(1, 1)
  if m == 'w' then
    local buf = {}
    return {
      write = function(self, ...) for _, x in ipairs({...}) do buf[#buf + 1] = tostring(x) end end,
      close = function()
        local v = kvEnc((table.concat(buf):gsub('^\239\187\191', '')))
        SKIN:Bang('!SetVariable', key, v)
        SKIN:Bang('!WriteKeyValue', 'Variables', key, v, SKIN:GetVariable('@') .. 'Variables.inc')
      end,
    }
  end
  if m ~= 'r' then return nil end
  local v = SKIN:GetVariable(key) or ''
  if v == '' then return nil end
  local text = kvDec(v)
  local it = (text:sub(-1) == '\n' and text or (text .. '\n')):gmatch('(.-)\n')
  return {
    lines = function() return it end,
    read = function(self, how) if how == '*a' then return text end return it() end,
    close = function() end,
  }
end
local function set(k, v) SKIN:Bang('!SetVariable', k, v) end
local function L(k) return SKIN:GetVariable('T_' .. k) or k end
local function fmt(f, t) return (L(f):gsub('{(%a)}', function(c) return t[c] or '' end)) end
local function trim(s) return ((s or ''):gsub('[\r\n|]', ' '):gsub('^%s+', ''):gsub('%s+$', '')) end
local function todayNoon()
  local t = os.date('*t')
  return os.time{year = t.year, month = t.month, day = t.day, hour = 12}
end
local function dkey(t) return os.date('%Y-%m-%d', t) end
local function dayNum(k)
  local y, m, d = k:match('^(%d+)%-(%d+)%-(%d+)$')
  return math.floor(os.time{year = tonumber(y), month = tonumber(m), day = tonumber(d), hour = 12} / 86400 + 0.5)
end

-- ---------- data, kept on this computer (survives reinstalls) ----------
-- H|slot|name|goal       one line per habit
-- D|YYYY-MM-DD|slot|count  one line per day a habit was ticked or counted
-- C|YYYY-MM-DD|name        one line per 21-day goal (its start day), in order
-- X|goal|day               one line per marked day (1..21) of a 21-day goal
local function dataPath() return V('SETTINGSPATH') .. V('Sk') .. '-aliskanliklar.txt' end
local function save()
  local f = io.open(dataPath(), 'wb')
  if not f then return end
  for s = 1, MAXS do
    if slots[s] ~= '' then f:write('H|' .. s .. '|' .. slots[s] .. '|' .. goal[s] .. '\n') end
  end
  for s = 1, MAXS do
    local keys = {}
    for k in pairs(done[s]) do keys[#keys + 1] = k end
    table.sort(keys)
    for _, k in ipairs(keys) do f:write('D|' .. k .. '|' .. s .. '|' .. done[s][k] .. '\n') end
  end
  for c, ch in ipairs(chal) do
    f:write('C|' .. ch.start .. '|' .. ch.name .. '\n')
    -- marks outside 1..21 are kept too, so moving the start back and forth never loses a ticked day
    for d = -90, 111 do if ch.days[d] then f:write('X|' .. c .. '|' .. d .. '\n') end end
  end
  f:close()
end
local function load()
  if loaded then return end
  loaded = true
  for s = 1, MAXS do slots[s] = ''; done[s] = {}; goal[s] = 1 end
  local f = io.open(dataPath(), 'rb')
  if f then
    for raw in f:lines() do
      local line = raw:gsub('\r', ''):gsub('^\239\187\191', '')
      local s, n = line:match('^H|(%d+)|(.*)$')
      if s and tonumber(s) and tonumber(s) <= MAXS then
        local nm, g = n:match('^(.*)|(%d+)$')
        slots[tonumber(s)] = nm or n
        goal[tonumber(s)] = math.max(1, tonumber(g or '1'))
      end
      local k, s2, c = line:match('^D|(%d+%-%d+%-%d+)|(%d+)|?(%d*)$')
      if k and tonumber(s2) and tonumber(s2) <= MAXS and tonumber(c ~= '' and c or '1') > 0 then
        done[tonumber(s2)][k] = tonumber(c ~= '' and c or '1')
      end
      local cs, cn = line:match('^C|(%d+%-%d+%-%d+)|(.*)$')
      if cs and #chal < MAXC then chal[#chal + 1] = {name = cn, start = cs, days = {}} end
      local xc, xd = line:match('^X|(%d+)|(%-?%d+)$')
      if xc and chal[tonumber(xc)] and tonumber(xd) >= -90 and tonumber(xd) <= 111 then chal[tonumber(xc)].days[tonumber(xd)] = true end
    end
    f:close()
  else
    for s = 1, 4 do slots[s] = L('Def' .. s) end
    goal[1] = 8
    save()
  end
end

local function ok(s, k) return (done[s][k] or 0) >= goal[s] end
local function streak(s)
  local t = todayNoon()
  if not ok(s, dkey(t)) then t = t - 86400 end
  local n = 0
  while ok(s, dkey(t)) do n = n + 1; t = t - 86400 end
  return n
end
local function best(s)
  local ns = {}
  for k in pairs(done[s]) do if ok(s, k) then ns[#ns + 1] = dayNum(k) end end
  table.sort(ns)
  local b, run, prev = 0, 0, nil
  for _, x in ipairs(ns) do
    if prev and x == prev + 1 then run = run + 1 else run = 1 end
    if run > b then b = run end
    prev = x
  end
  return b
end

-- ---------- theme ----------
function themePath() return V('SETTINGSPATH') .. V('Sk') .. '-tema.txt' end
-- tema dosyasi: "renk|tasarim|mod" (eski kurulumlarda yalnizca "renk")
local function cur()
  local st = V('Style'); if st ~= 'sade' then st = 'pastel' end
  local md = V('Mode'); if md ~= 'koyu' then md = 'acik' end
  local th = V('Theme'); if th == '' then th = 'pembe' end
  return th, st, md
end
function writeTheme(th, st, md)
  local p = PALETTES[st .. '/' .. md .. '/' .. th]
  if not p then return false end
  -- Rainmeter's own bang, not io.open: it writes on every Windows user name
  local inc = V('@') .. 'Tema.inc'
  for k, v in pairs(p) do SKIN:Bang('!WriteKeyValue', 'Variables', k, v, inc) end
  return true
end
local function applyTheme(th, st, md)
  local f = io.open(themePath(), 'w')
  if f then f:write(th .. '|' .. st .. '|' .. md .. '\n'); f:close() end
  -- renk/mod ana ekrandan degistiyse yenilemeden sonra yine ana ekran acilsin
  SKIN:Bang('!WriteKeyValue', 'Variables', 'StartView', view == 'set' and 'set' or 'main', V('@') .. 'Variables.inc')
  if writeTheme(th, st, md) then SKIN:Bang('!Refresh') end
end

function ToggleMode()
  local th, st, md = cur()
  applyTheme(th, st, md == 'koyu' and 'acik' or 'koyu')
end

function SetTheme(i)
  local th, st, md = cur()
  if not THEMES[i] or THEMES[i] == th then return end
  applyTheme(THEMES[i], st, md)
end

function SetStyle(v)
  local th, st, md = cur()
  if v ~= st then applyTheme(th, v, md) end
end

function SetMode(v)
  local th, st, md = cur()
  if v ~= md then applyTheme(th, st, v) end
end

-- ---------- start ----------
function Initialize()
  -- after a reinstall the skin comes back pink: put the saved colour back
  local f = io.open(themePath(), 'r')
  if f then
    local want = (f:read('*l') or ''):gsub('^\239\187\191', ''):gsub('%s', '')
    f:close()
    local th, st, md = want:match('^(%a+)|?(%a*)|?(%a*)$')
    local cth, cst, cmd = cur()
    th = th or cth
    st = (st == 'sade') and 'sade' or 'pastel'
    md = (md == 'koyu') and 'koyu' or 'acik'
    if PALETTES[st .. '/' .. md .. '/' .. th] and (th ~= cth or st ~= cst or md ~= cmd) and writeTheme(th, st, md) then
      SKIN:Bang('!Refresh')
      return
    end
  end
  load()
  if V('StartView') ~= '' then
    local v = V('StartView')
    SKIN:Bang('!WriteKeyValue', 'Variables', 'StartView', '', V('@') .. 'Variables.inc')
    Show(v)
  else
    Show('mini')
  end
end

local sizeChecked = false
function Update()
  if not sizeChecked then
    sizeChecked = true
    if SizeCheck() then return 0 end
  end
  local now = os.time()
  local t = os.date('*t', now)
  if t.day ~= lastDay then
    lastDay = t.day
    Draw()
  end
  if chArm and now - chArm.at > 6 then
    chArm = nil
    Draw()
  end
  if armed and now - armedAt > 6 then
    armed = nil
    status = ''
    Draw()
  end
  return 0
end

-- ---------- views ----------
function Show(v)
  -- acik pencere diger widget simgelerinin ustunde dursun (kapatma dugmesi altta kalmasin), kapaninca normale donsun
  if (v == 'mini') ~= (view == 'mini') or not zSet then
    SKIN:Bang('!ZPos', v == 'mini' and '0' or '1')
    zSet = true
  end
  view = v
  armed = nil
  chArm = nil
  status = ''
  Draw()
end

function Toggle()
  if view == 'mini' then Show('main') else Show('mini') end
end

function Draw()
  load()
  local today = todayNoon()
  local tk = dkey(today)
  local t = os.date('*t', today)
  set('DateLbl', fmt('DateFmt', {d = t.day, M = L('M' .. t.month), W = L('D' .. t.wday)}))

  -- last 7 days, oldest on the left
  for k = 1, 7 do
    local w = os.date('*t', today - (7 - k) * 86400).wday
    set('W' .. k, L('DM' .. w))
  end

  rows = {}
  counters = {}
  for s = 1, MAXS do if slots[s] ~= '' then rows[#rows + 1] = s end end
  local n, nd = #rows, 0
  for r = 1, MAXS do
    local s = rows[r]
    if s then
      local col = slotcol()[s]
      local isDone = ok(s, tk)
      if isDone then nd = nd + 1 end
      local cnt = done[s][tk] or 0
      counters[r] = goal[s] > 1
      set('R' .. r .. 'Q', (goal[s] > 1 and not isDone) and tostring(cnt) or '')
      set('R' .. r .. 'Cnt', goal[s] > 1 and (cnt .. '/' .. goal[s]) or '')
      set('R' .. r .. 'N', slots[s])
      set('R' .. r .. 'C', col)
      set('R' .. r .. 'F', isDone and '255' or '0')
      set('R' .. r .. 'K', isDone and '255' or '0')
      set('R' .. r .. 'Bg', (isDone and V('Style') ~= 'sade') and V('Soft') or V('Card'))
      local st = streak(s)
      set('R' .. r .. 'S', tostring(st))
      set('R' .. r .. 'SC', st > 0 and '255,150,90' or V('Line'))
      set('R' .. r .. 'SI', st > 0 and '255,214,102' or V('Line'))
      set('R' .. r .. 'B', fmt('Best', {b = best(s)}))
      for k = 1, 7 do
        local dk = dkey(today - (7 - k) * 86400)
        local c = done[s][dk] or 0
        set('R' .. r .. 'D' .. k .. 'A', c >= goal[s] and '255' or (c > 0 and '90' or '0'))
      end
    end
  end

  -- footer
  local foot = (n == 0) and 150 or (118 + n * 56 + 6)
  set('FootY', tostring(foot))
  set('ProgW', tostring(n > 0 and math.max(nd > 0 and 12 or 0, math.floor(372 * nd / n)) or 0))
  set('ProgTxt', n > 0 and fmt('Progress', {n = nd, t = n}) or '')
  local msg = ''
  if n > 0 then
    if nd == n then msg = L('Msg3')
    elseif nd == 0 then msg = L('Msg0')
    elseif n - nd == 1 then msg = L('Msg2')
    else msg = L('Msg1') end
  end
  set('Msg', msg)

  -- mini badge: how many are left today
  if n == 0 then set('BadgeA', '0'); set('Badge', '')
  elseif nd == n then set('BadgeA', '255'); set('Badge', '✓'); set('BadgeCol', '96,196,150')
  else set('BadgeA', '255'); set('Badge', tostring(n - nd)); set('BadgeCol', V('Red')) end

  -- settings slots
  for s = 1, MAXS do
    if slots[s] ~= '' then
      set('S' .. s .. 'N', slots[s]); set('S' .. s .. 'T', V('Ink')); set('S' .. s .. 'D', slots[s])
      set('S' .. s .. 'X', armed == s and L('DelArm') or '×')
      set('S' .. s .. 'DA', '255')
      set('S' .. s .. 'G', fmt('Times', {n = goal[s]})); set('S' .. s .. 'GV', tostring(goal[s]))
    else
      set('S' .. s .. 'N', L('AddNew')); set('S' .. s .. 'T', V('Mute')); set('S' .. s .. 'D', '')
      set('S' .. s .. 'X', '')
      set('S' .. s .. 'DA', '90')
      set('S' .. s .. 'G', ''); set('S' .. s .. 'GV', '')
    end
  end
  for i, th in ipairs(THEMES) do set('Sw' .. i .. 'A', th == V('Theme') and '255' or '0') end
  SizeLabels()
  set('ModeIco', V('Mode') == 'koyu' and '\226\152\128' or '\226\152\190')
  local sade, koyu = V('Style') == 'sade', V('Mode') == 'koyu'
  set('StPF', sade and V('Soft') or V('Pink2')); set('StPT', sade and V('Berry') or V('OnAcc'))
  set('StSF', sade and V('Pink2') or V('Soft')); set('StST', sade and V('OnAcc') or V('Berry'))
  set('MdAF', koyu and V('Soft') or V('Pink2')); set('MdAT', koyu and V('Berry') or V('OnAcc'))
  set('MdKF', koyu and V('Pink2') or V('Soft')); set('MdKT', koyu and V('OnAcc') or V('Berry'))
  set('Status', status)
  set('BobTxt', V('Bob') == '1' and L('On') or L('Off'))

  -- tabs
  set('TabAF', view == 'main' and V('Pink2') or '0,0,0,0'); set('TabAT', view == 'main' and V('OnAcc') or V('Berry'))
  set('TabBF', view == 'ch' and V('Pink2') or '0,0,0,0'); set('TabBT', view == 'ch' and V('OnAcc') or V('Berry'))

  -- 21-day goals
  local todayN = dayNum(tk)
  for c = 1, MAXC do
    local ch = chal[c]
    if ch then
      local ti = todayN - dayNum(ch.start) + 1
      local col = slotcol()[(c + 1) % 6 + 1]
      local cnt = 0
      for d = 1, 21 do
        local st
        if ch.days[d] then cnt = cnt + 1; st = 'done'
        elseif d == ti then st = 'today'
        elseif d < ti then st = 'miss'
        else st = 'future' end
        local P = 'C' .. c .. 'D' .. d
        if st == 'done' then set(P .. 'F', col .. ',255'); set(P .. 'S', col .. ',255'); set(P .. 'T', V('OnAcc') .. ',255'); set(P .. 'W', '1.5')
        elseif st == 'today' then set(P .. 'F', V('Card') .. ',255'); set(P .. 'S', V('Berry') .. ',255'); set(P .. 'T', V('Berry') .. ',255'); set(P .. 'W', '2.5')
        elseif st == 'miss' then set(P .. 'F', V('Line') .. ',255'); set(P .. 'S', V('Line') .. ',255'); set(P .. 'T', V('Mute') .. ',255'); set(P .. 'W', '1.5')
        else set(P .. 'F', '255,255,255,0'); set(P .. 'S', V('Line') .. ',255'); set(P .. 'T', V('Mute') .. ',130'); set(P .. 'W', '1.5') end
      end
      local run, d = 0, math.min(ti, 21)
      if not ch.days[d] then d = d - 1 end
      while d >= 1 and ch.days[d] do run = run + 1; d = d - 1 end
      local y, m, dd = ch.start:match('^(%d+)%-(%d+)%-(%d+)$')
      set('C' .. c .. 'N', ch.name)
      set('C' .. c .. 'Col', col)
      set('C' .. c .. 'Start', fmt('ChStart', {d = tonumber(dd), m = L('MS' .. tonumber(m))}))
      set('C' .. c .. 'Cnt', cnt .. '/21')
      local stt
      if cnt == 21 then stt = L('ChDone')
      elseif ti > 21 then stt = L('ChOver')
      elseif run >= 2 then stt = fmt('ChStreak', {n = run})
      else stt = fmt('ChDay', {d = math.max(1, ti)}) end
      set('C' .. c .. 'Msg', stt)
      set('C' .. c .. 'Re', (chArm and chArm.c == c and chArm.kind == 're') and L('ChSure') or L('ChRestart'))
      set('C' .. c .. 'Del', (chArm and chArm.c == c and chArm.kind == 'del') and L('ChSure') or L('ChDel'))
      set('C' .. c .. 'DV', ch.name)
    else
      set('C' .. c .. 'DV', '')
    end
  end
  local nc = #chal
  local chH = 120 + 128 * nc + (nc < MAXC and 40 or -8) + 16

  -- which meters are visible
  local show = {}
  if view == 'main' then
    show = {Panel = 1, Main = 1, Tabs = 1}
    if n == 0 then show.Empty = 1 else show.Foot = 1 end
    for r = 1, n do show['R' .. r] = 1; if counters[r] then show['M' .. r] = 1 end end
    set('PanelH', tostring(foot + 80))
  elseif view == 'ch' then
    show = {Panel = 1, Tabs = 1, Ch = 1}
    for c = 1, nc do show['C' .. c] = 1 end
    if nc < MAXC then show['N' .. (nc + 1)] = 1 end
    set('PanelH', tostring(chH))
  elseif view == 'set' then
    show = {Panel = 1, Set = 1}
    set('PanelH', '722')
  end
  for _, g in ipairs({'Panel', 'Main', 'Empty', 'Foot', 'Set', 'R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'Tabs', 'Ch', 'C1', 'C2', 'C3', 'N1', 'N2', 'N3'}) do
    SKIN:Bang(show[g] and '!ShowMeterGroup' or '!HideMeterGroup', g)
  end
  if V('IconHide') == '1' then SKIN:Bang('!HideMeter', 'MeterHeadIcon') end
  SKIN:Bang('!UpdateMeter', '*')
  SKIN:Bang('!Redraw')
end

-- ---------- ticking ----------
local function setCount(s, dk, c)
  done[s][dk] = (c > 0) and c or nil
  save()
  Draw()
end

-- a simple habit flips on and off; a counted one goes up by one (the minus button takes one back)
function Tick(r)
  local s = rows[r]
  if not s then return end
  local dk = dkey(todayNoon())
  local c = done[s][dk] or 0
  if goal[s] == 1 then setCount(s, dk, c > 0 and 0 or 1)
  else setCount(s, dk, math.min(99, c + 1)) end
end

function Minus(r)
  local s = rows[r]
  if not s then return end
  local dk = dkey(todayNoon())
  local c = done[s][dk] or 0
  if c > 0 then setCount(s, dk, c - 1) end
end

-- a dot on an earlier day fills that whole day, or empties it
function Dot(r, k)
  local s = rows[r]
  if not s then return end
  local dk = dkey(todayNoon() - (7 - k) * 86400)
  setCount(s, dk, ok(s, dk) and 0 or goal[s])
end

function Goal(s)
  if slots[s] == '' then return end
  local g = tonumber((V('NewGoal'):match('%d+'))) or goal[s]
  goal[s] = math.max(1, math.min(99, g))
  save()
  Draw()
end

-- ---------- editing ----------
function Rename(s)
  local name = trim(V('NewName'))
  if name == '' or name == L('AddNew') then return end
  if slots[s] == '' then goal[s] = 1 end
  slots[s] = name
  save()
  Draw()
end

function Del(s)
  if slots[s] == '' then return end
  if armed ~= s then
    armed = s
    armedAt = os.time()
    status = L('DelHint')
    Draw()
    return
  end
  armed = nil
  status = ''
  slots[s] = ''
  done[s] = {}
  goal[s] = 1
  save()
  Draw()
end

function ToggleLang()
  local l = V('Lang') == 'en' and 'tr' or 'en'
  SKIN:Bang('!WriteKeyValue', 'Variables', 'Lang', l, V('@') .. 'Variables.inc')
  SKIN:Bang('!WriteKeyValue', 'Variables', 'StartView', 'set', V('@') .. 'Variables.inc')
  SKIN:Bang('!Refresh')
end

function ToggleBob()
  local b = V('Bob') == '1' and '0' or '1'
  SKIN:Bang('!WriteKeyValue', 'Variables', 'Bob', b, V('@') .. 'Variables.inc')
  set('Bob', b)
  Draw()
end

-- ---------- 21-day goals ----------
function ChName(c)
  local name = trim(V('NewCh'))
  if name == '' then return end
  if chal[c] then chal[c].name = name
  elseif c == #chal + 1 and c <= MAXC then chal[c] = {name = name, start = dkey(todayNoon()), days = {}} end
  save()
  Draw()
end

function ChDot(c, d)
  local ch = chal[c]
  if not ch then return end
  local ti = dayNum(dkey(todayNoon())) - dayNum(ch.start) + 1
  if d > ti then return end  -- the future cannot be ticked yet
  ch.days[d] = (not ch.days[d]) or nil
  save()
  Draw()
end

local function armCh(c, kind)
  if chArm and chArm.c == c and chArm.kind == kind then chArm = nil; return true end
  chArm = {c = c, kind = kind, at = os.time()}
  Draw()
  return false
end

function ChRestart(c)
  if not chal[c] or not armCh(c, 're') then return end
  chal[c].start = dkey(todayNoon())
  chal[c].days = {}
  save()
  Draw()
end

function ChDel(c)
  if not chal[c] or not armCh(c, 'del') then return end
  table.remove(chal, c)
  save()
  Draw()
end

-- move the start day: earlier (-1) for a goal begun on paper before the widget, or back later (+1)
-- marks stay on their dates, so their day numbers shift with the start
function ChShift(c, dir)
  local ch = chal[c]
  if not ch then return end
  local st = dayNum(ch.start)
  local today = dayNum(dkey(todayNoon()))
  if dir > 0 and st >= today then return end
  if dir < 0 and today - st >= 60 then return end
  local y, m, d = ch.start:match('^(%d+)%-(%d+)%-(%d+)$')
  ch.start = dkey(os.time{year = tonumber(y), month = tonumber(m), day = tonumber(d), hour = 12} + dir * 86400)
  local nd = {}
  for k in pairs(ch.days) do
    local j = k - dir
    if j >= -90 and j <= 111 then nd[j] = true end
  end
  ch.days = nd
  save()
  Draw()
end

-- ---------- boyut (%100 / %125 / %150) ----------
-- Her boyut ayri bir .ini dosyasi (Ad.ini, Ad-125.ini, Ad-150.ini): her sey o boyutta cizildigi icin bulanmaz.
local function sizeKey()
  local s = SKIN:GetVariable('Size') or ''
  if s ~= '125' and s ~= '150' then s = '100' end
  return s
end
local function sizeFile(s)
  local base = (SKIN:GetVariable('CURRENTFILE') or ''):gsub('%-1[25][05]%.ini$', ''):gsub('%.ini$', '')
  return base .. (s == '100' and '' or '-' .. s) .. '.ini'
end
function SetSize(s, back)
  if s ~= '100' and s ~= '125' and s ~= '150' then return end
  SKIN:Bang('!WriteKeyValue', 'Variables', 'Size', s, SKIN:GetVariable('@') .. 'Variables.inc')
  if s == (SKIN:GetVariable('MySize') or '100') then return end
  if back then SKIN:Bang('!WriteKeyValue', 'Variables', 'StartView', back, SKIN:GetVariable('@') .. 'Variables.inc') end
  SKIN:Bang('!ActivateConfig', SKIN:GetVariable('CURRENTCONFIG'), sizeFile(s))
end
-- guncellemeden sonra Rainmeter %100 dosyasini acar: kayitli boyuta geri don
-- ilk kurulumda boyutu Windows ekran olcegine gore sec (sonra Ayarlar > Boyut'tan degisir)
local function autoSize()
  local d = SKIN:GetMeasure('MeasureSzDpi')
  local a = SKIN:GetMeasure('MeasureSzAware')
  if not d or not a then return '100' end
  SKIN:Bang('!UpdateMeasure', 'MeasureSzDpi')
  SKIN:Bang('!UpdateMeasure', 'MeasureSzAware')
  -- Rainmeter keskin modda degilse Windows zaten buyutuyor: %100 kalsin
  if not (a:GetStringValue() or ''):upper():find('HIGHDPIAWARE', 1, true) then return '100' end
  local dpi = tonumber(d:GetStringValue()) or d:GetValue() or 96
  if dpi >= 138 then return '150' elseif dpi >= 114 then return '125' end
  return '100'
end
function SizeCheck()
  if (SKIN:GetVariable('Size') or '') == '' then
    local s = autoSize()
    SKIN:Bang('!SetVariable', 'Size', s)
    SKIN:Bang('!WriteKeyValue', 'Variables', 'Size', s, SKIN:GetVariable('@') .. 'Variables.inc')
  end
  if sizeKey() ~= (SKIN:GetVariable('MySize') or '100') then
    SKIN:Bang('!ActivateConfig', SKIN:GetVariable('CURRENTCONFIG'), sizeFile(sizeKey()))
    return true
  end
  FixInputs()
  return false
end
-- keskin modda (yuksek DPI) Windows yazi kutusunun harflerini bir kez daha buyutuyor; boyut tam sayi olmali, kesirliyse yazi hic gorunmuyor
function FixInputs()
  local list = SKIN:GetVariable('InFonts') or ''
  if list == '' then return end
  local a = SKIN:GetMeasure('MeasureSzAware')
  local d = SKIN:GetMeasure('MeasureSzDpi')
  if not a or not d then return end
  SKIN:Bang('!UpdateMeasure', 'MeasureSzDpi')
  SKIN:Bang('!UpdateMeasure', 'MeasureSzAware')
  if not (a:GetStringValue() or ''):upper():find('HIGHDPIAWARE', 1, true) then return end
  local f = (tonumber(d:GetStringValue()) or d:GetValue() or 96) / 96
  if f <= 1.01 then return end
  for name, fs in list:gmatch('([^:|]+):([0-9.]+)') do
    SKIN:Bang('!SetOption', name, 'FontSize', tostring(math.max(6, math.floor(tonumber(fs) / f + 0.5))))
    SKIN:Bang('!UpdateMeasure', name)
  end
end
function SizeLabels()
  local k = sizeKey()
  for _, s in ipairs({'100', '125', '150'}) do
    SKIN:Bang('!SetVariable', 'Sz' .. s, (k == s and '\226\156\147 ' or '') .. '%' .. s)
  end
end
-- Lua'nin dogrudan piksel verdigi yerler icin olcek
function ZZ() return tonumber(SKIN:GetVariable('Z')) or 1 end
