--[[
    live-preview.lua  (part of rained-visualiser)

    Sends the level you are editing to the preview window, unsaved changes
    included. It never touches your own level files and never marks them as saved.

    It does nothing unless the preview window is open: the window keeps a small
    "viewer.on" file fresh, and this script goes quiet when that file goes stale.

    Files written to LIVE_DIR:
      view.txt       where the editor view is (rewritten when it moves)
      snap_N.txt/png full copy of the level (a new N every time)
      latest.txt     which snapshot is newest
      delta_N.txt    cells changed since snapshot N, written while you are drawing

    File read from LIVE_DIR besides viewer.on:
      refresh.txt    changes when the preview window wants a new snapshot, after an undo or redo
--]]
if rained.isBatchMode() then return end

local LIVE_DIR = [[@LIVE_DIR@]]
local VERSION = 2               -- LINK_VERSION in rained_visualiser.py; raise both when the window needs the new script

local imgui = require("imgui")

local SCAN_BUDGET = 0.0015      -- seconds per frame spent looking for changed cells
local MIN_SNAP_GAP = 0.15       -- seconds between full snapshots
local CELL_SNAP_WAIT = 1.0      -- cell edits already went out as a delta, so their snapshot can wait for a pause

local clock = os.clock
local active, activeCheck = nil, 0
local snapId, prevSnap = os.time() * 10, nil
local lastSnapTime, wantSnap, notBefore = -10, false, 0
local mouseWasDown = false
local known, scanX, scanDoc = {}, 0, nil
local lastView, lastViewTime, lastSig, sigTime = "", 0, "", 0
local nearMouse, broken = true, false
local lastRefresh, refreshCheck = nil, 0
os.remove(LIVE_DIR .. "error.txt")

local function writeFile(name, text, mode)
    local f = io.open(LIVE_DIR .. name, mode or "wb")
    if not f then return false end
    f:write(text)
    f:close()
    return true
end

-- returns the id of the open preview window, or nil
local function openViewer()
    local f = io.open(LIVE_DIR .. "viewer.on", "rb")
    if not f then return nil end
    local t, id = (f:read("a") or ""):match("^(%d+) (%d+)")
    f:close()
    if t and math.abs(os.time() - tonumber(t)) < 6 then return id end
end

-- true once for every request from the preview window
local function refreshAsked()
    local f = io.open(LIVE_DIR .. "refresh.txt", "rb")
    if not f then return false end
    local s = f:read("a") or ""
    f:close()
    if s == lastRefresh or not s:find("END", 1, true) then return false end
    lastRefresh = s
    return true
end

local function docKey()
    local lv = rained.level
    return table.concat({ tostring(rained.getActiveDocument()), lv.name, lv.width, lv.height }, "|")
end

local function sendView(now)
    if now - lastViewTime < 0.03 then return end
    lastViewTime = now
    local v = rained.view
    local s = string.format("%.2f %.2f %.4f %d %s %d %d %.3f v%d END\n", v.viewX, v.viewY, v.viewZoom,
        v.workLayer, v.palettesEnabled and "1" or "0", v.palette1, v.palette2, v.paletteMix, VERSION)
    if s ~= lastView and writeFile("view.txt", s) then lastView = s end
end

-- changes that are not in the cells: props, cameras, effects, level settings
local function signature()
    local lv, t = rained.level, {}
    t[1] = tostring(lv.hasSunlight) .. tostring(lv.hasWater) .. lv.waterLevel .. "," .. lv.tileSeed
    for _, c in ipairs(rained.cameras.getCameras()) do t[#t + 1] = c.x .. "," .. c.y end
    for i = 1, rained.effects.getCount() do t[#t + 1] = rained.effects.getEffectName(i) end
    local props = rained.props.getProps()
    t[#t + 1] = #props
    for i = 1, math.min(#props, 200) do
        local q = props[i]:getQuad()
        t[#t + 1] = q[1].x .. "," .. q[1].y .. "," .. q[3].x .. "," .. q[3].y .. "," .. props[i].depthOffset
    end
    return table.concat(t, ";")
end

local function cellString(x, y, l)
    local c = rained.cells
    local tile, rx, ry, rl = c.getTileData(x, y, l)
    return table.concat({ c.getGeo(x, y, l), table.concat(c.getObjects(x, y, l), ","),
        c.getMaterial(x, y, l) or "", tile or "", rx or -1, ry or -1, rl or -1 }, "\t")
end

local function snapshot(now)
    snapId = snapId + 1
    local base = LIVE_DIR .. "snap_" .. snapId
    rained.level.save(base .. ".txt", { noOpen = true, noHistory = true })
    writeFile("latest.txt", string.format("%d\t%s\t%s\tEND\n", snapId, rained.level.name, rained.level.filePath or ""))
    if prevSnap then
        for _, n in ipairs({ "snap_" .. prevSnap .. ".txt", "snap_" .. prevSnap .. ".png", "delta_" .. prevSnap .. ".txt" }) do
            os.remove(LIVE_DIR .. n)
        end
    end
    prevSnap = snapId - 1
    lastSnapTime, wantSnap = now, false
end

local out       -- lines for the delta file, collected during one frame

local function checkCell(x, y, l)
    local col = known[x]
    if not col then return end
    local s, k = cellString(x, y, l), y * 3 + l
    if col[k] ~= s then
        if col[k] ~= nil then
            out = out or {}
            out[#out + 1] = table.concat({ x, y, l, s, "END\n" }, "\t")
        end
        col[k] = s
    end
end

-- where Rained's level view starts on screen, from its saved window layout
local canvasX, canvasY = 16, 130
do
    local f = io.open(rained.getConfigDirectory() .. "/imgui.ini", "rb")
    if f then
        local x, y = f:read("a"):match("%[Window%]%[Level%]%s+Pos=(%-?%d+),(%-?%d+)")
        if x then canvasX, canvasY = tonumber(x) + 8, tonumber(y) + 80 end
        f:close()
    end
end

-- while drawing, check around the cursor every frame so strokes show up straight away
local function scanNearMouse()
    local mx, my = imgui.GetMousePos(0, 0)      -- it needs two numbers to fill in
    local v, lv = rained.view, rained.level
    local cx = math.floor(((mx - canvasX) / v.viewZoom + v.viewX) / 20)
    local cy = math.floor(((my - canvasY) / v.viewZoom + v.viewY) / 20)
    for x = math.max(0, cx - 3), math.min(lv.width - 1, cx + 3) do
        for y = math.max(0, cy - 3), math.min(lv.height - 1, cy + 3) do
            for l = 1, 3 do checkCell(x, y, l) end
        end
    end
end

-- everywhere else, look through a few columns per frame
local function scan(now, budget)
    local w, h = rained.level.width, rained.level.height
    repeat
        known[scanX] = known[scanX] or {}
        for y = 0, h - 1 do
            for l = 1, 3 do checkCell(scanX, y, l) end
        end
        scanX = (scanX + 1) % w
    until clock() - now > budget or scanX == 0
end

local function update()
    local now = clock()
    if now - activeCheck > 1 then
        activeCheck = now
        local was = active
        active = openViewer()
        if active and active ~= was then wantSnap, lastView, known, scanX = true, "", {}, 0 end
    end
    if not active or not rained.isDocumentOpen() then return end

    local key = docKey()
    if key ~= scanDoc then scanDoc, known, scanX, wantSnap = key, {}, 0, true end

    sendView(now)
    local down = imgui.IsAnyMouseDown()
    out = nil
    if down and nearMouse then
        -- only a speed-up: the scan below finds the same changes a little later
        local ok, err = pcall(scanNearMouse)
        if not ok then
            nearMouse = false
            print("live-preview: can't follow the mouse: " .. tostring(err))
        end
    end
    scan(now, down and SCAN_BUDGET * 2 or SCAN_BUDGET)
    if out then
        writeFile("delta_" .. snapId .. ".txt", table.concat(out), "ab")
        wantSnap, notBefore = true, now + CELL_SNAP_WAIT
    end

    if mouseWasDown and not down then
        -- light and effect painting is only visible in a snapshot, so send one soon after letting go
        wantSnap, notBefore = true, math.max(notBefore, now + 0.25)
    elseif down then
        notBefore = math.max(notBefore, now + 0.25)
    end
    mouseWasDown = down

    -- undoing light or effects doesn't show in anything this script checks, so the preview window says when.
    -- Rained may handle the key a moment later, hence the short wait.
    if now - refreshCheck > 0.03 then
        refreshCheck = now
        if refreshAsked() then
            notBefore = wantSnap and math.min(notBefore, now + 0.1) or now + 0.1
            wantSnap = true
        end
    end

    if not down and now - sigTime > 0.25 then
        sigTime = now
        local s = signature()
        if s ~= lastSig then lastSig, wantSnap = s, true end
    end

    -- a full snapshot would cut a brush stroke short, so wait until the mouse is up
    -- and no undo step is being recorded
    if wantSnap and now >= notBefore and not down and not rained.history.isChangeActive() and now - lastSnapTime > MIN_SNAP_GAP then
        snapshot(now)
    end
end

rained.onUpdate(function()
    if broken then return end
    local ok, err = pcall(update)
    if not ok then
        broken = true
        print("live-preview stopped: " .. tostring(err))
        writeFile("error.txt", tostring(err))
    end
end)
