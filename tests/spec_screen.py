"""Spec tests of a building's screen: which storages, what is in them, how the screen is drawn, the top panels, alerts,
rates and history, the settings menu, the keys and the mounts (STORE-, DISP-, KIND-, ALERT-, HIST-, SET-, KEY-,
MOUNT-). They run the mod's real Lua on Lua 5.1 with the engine stubs of run_tests.py, and record what is drawn.
Run by tests/run_all.py."""
import run_tests as R
from run_tests import check

# records every text with its color, size, alignment and boldness, and reads the bars back in design units
REC = r"""
drawn = {}
textCalls = {}
local cur = {1, 1, 1, 1}
local curAlign, curBold = 0, false
function setTextColor(r, g, b, a) cur = {r, g, b, a} table.insert(textCalls, {"color", r, g, b, a}) end
function setTextAlignment(a) curAlign = a table.insert(textCalls, {"align", a}) end
function setTextBold(b) curBold = b table.insert(textCalls, {"bold", b}) end
function setTextVerticalAlignment(a) table.insert(textCalls, {"valign", a}) end
local baseRender = renderText3D
function renderText3D(x, y, z, rx, ry, rz, size, str)
    baseRender(x, y, z, rx, ry, rz, size, str)
    table.insert(drawn, {text = str, r = cur[1], g = cur[2], b = cur[3], size = size, align = curAlign, bold = curBold,
        x = x, y = y, z = z})
end
widthCalls = 0
local baseWidth = getText3DWidth
function getText3DWidth(size, str) widthCalls = widthCalls + 1 return baseWidth(size, str) end
local baseFrame = frame
function frame() drawn = {} textCalls = {} baseFrame() end
function T(str) for _, d in ipairs(drawn) do if d.text == str then return d end end return nil end
function TP(prefix) for _, d in ipairs(drawn) do if string.sub(d.text, 1, #prefix) == prefix then return d end end return nil end
function C(name) return StorageMonitor.COLORS[name] end
-- a text below v (the list, not the top panel)
function TV(str, v)
    for _, d in ipairs(drawn) do
        local _, dv = uv(d)
        if d.text == str and dv > v then return d end
    end
    return nil
end
function isColor(d, c, k)
    k = k or 1
    return d ~= nil and c ~= nil and math.abs(d.r - c[1] * k) < 1e-6 and math.abs(d.g - c[2] * k) < 1e-6 and math.abs(d.b - c[3] * k) < 1e-6
end
function textIs(str, colorName) return isColor(T(str), C(colorName)) end
SCALE = 1.5                -- a 2.4 m screen is 1.5 m high: one design unit
function uv(d) return d.x / SCALE + 0.8, 0.5 - (d.y - 2) / SCALE end
function barList()
    local list = {}
    for n, sh in pairs(shapes) do
        if sh.visible and nodeMaterial[n] == nil then
            local p = nodes[n]
            local u0, v0 = p[1] / SCALE + 0.8, 0.5 - p[2] / SCALE
            table.insert(list, {node = n, u0 = u0, v0 = v0, u1 = u0 + sh.w / SCALE, v1 = v0 + sh.h / SCALE,
                r = sh.color[1] / 0.2, g = sh.color[2] / 0.2, b = sh.color[3] / 0.2, z = p[3]})
        end
    end
    table.sort(list, function(a, b) if math.abs(a.v0 - b.v0) > 1e-9 then return a.v0 < b.v0 end return a.u0 < b.u0 end)
    return list
end
-- bars between v0 and v1 (their top edge) in a color
function barsAt(v0, v1, colorName, k)
    local out = {}
    for _, b in ipairs(barList()) do
        if b.v0 >= v0 - 1e-6 and b.v0 <= v1 + 1e-6 and (colorName == nil or isColor(b, C(colorName), k)) then table.insert(out, b) end
    end
    return out
end
function texts() local out = {} for _, d in ipairs(drawn) do table.insert(out, d.text) end return out end
function alertKeys()
    local ids = {}
    for _, a in ipairs(m.spec_storageMonitor.alertList) do table.insert(ids, a.key) end
    return table.concat(ids, ",")
end
function alertTexts()
    local ids = {}
    for _, a in ipairs(m.spec_storageMonitor.alertList) do table.insert(ids, a.text) end
    return table.concat(ids, "|")
end
function pickName(monitor, name)
    for _, c in ipairs(StorageMonitor.collectStorageCandidates(monitor)) do
        if c.name == name then
            set(monitor, "pick", {c.anchor[1], c.anchor[2]})
            monitor:rescanStorageMonitor()
            frame()
            return c
        end
    end
    error("no candidate " .. name)
end
function entryNames(monitor)
    local out = {}
    for _, c in ipairs(StorageMonitor.collectStorageCandidates(monitor)) do table.insert(out, c.name) end
    return table.concat(out, "|")
end
function placeable(name, x, z, farm)
    local p = {rootNode = newNode(x, 0, z), name = name, farm = farm or 1}
    function p:getName() return self.name end
    function p:getOwnerFarmId() return self.farm end
    return p
end
g_i18n.formatMoney = function(self, v) return "$" .. StorageMonitor.groupDigits(v) end
-- the option dialog, with its text
OptionDialog = {show = function(callback, title, text, options)
    table.insert(dialogs, {callback = callback, title = title, text = text, options = options})
end}
"""


def rt(*snippets):
    lua = R.new_runtime()
    lua.execute(R.WORLD)
    lua.execute(REC)
    for s in snippets:
        lua.execute(s)
    return lua


def L(lua, expr):
    return lua.eval(expr)


def tlist(lua):
    return list(lua.eval("texts()").values())


# ---------------------------------------------------------------------------------------------------------------
# STORE: the entries nearby and what is in them
# ---------------------------------------------------------------------------------------------------------------

def test_entries():
    lua = rt("""
        AccessHandler = {EVERYONE = 0}
        -- a building without a name, an open storage, one of nobody's, one of another farm
        noName = {rootNode = newNode(6, 0, -3)}
        function noName:getOwnerFarmId() return 1 end
        noName.spec_silo = {storages = {makeStorage({[100] = 5}, 1000, {}, 6, -3)}}
        open = placeable("Open Silo", 8, 0, 0)
        open.spec_silo = {storages = {makeStorage({[100] = 5}, 1000, {}, 8, 0, 0)}}
        nobody = placeable("Nobody Silo", 9, 0)
        local s = makeStorage({[100] = 5}, 1000, {}, 9, 0)
        s.getOwnerFarmId = nil
        nobody.spec_silo = {storages = {s}}
        -- another farm's bunker silo next to the monitor: its heap is the other farm's
        theirBunker = placeable("Their Bunker", 3, 0, 2)
        theirBunker.spec_bunkerSilo = {bunkerSilo = {state = 0, fillLevel = 1000, inputFillType = 101, outputFillType = 100}}
        -- on the ground the distance is x and z: a tall one 3, 4 m away is 5 m away
        tall = placeable("Tall Silo", 3, -4)
        nodes[tall.rootNode] = {3, 50, -4}
        tall.spec_silo = {storages = {makeStorage({[100] = 5}, 1000, {}, 3, -4)}}
        nodes[tall.spec_silo.storages[1].rootNode] = {3, 50, -4}
        -- 39 m and 41 m away
        in39 = placeable("Edge Silo", 39, 0) in39.spec_silo = {storages = {makeStorage({[100] = 5}, 1000, {}, 39, 0)}}
        out41 = placeable("Beyond Silo", 0, 41) out41.spec_silo = {storages = {makeStorage({[100] = 5}, 1000, {}, 0, 41)}}
        -- two at the same distance: by name
        zz = placeable("Zed Silo", 0, -12) zz.spec_silo = {storages = {makeStorage({[100] = 5}, 1000, {}, 0, -12)}}
        aa = placeable("Ace Silo", 0, 12) aa.spec_silo = {storages = {makeStorage({[100] = 5}, 1000, {}, 0, 12)}}
        for _, p in ipairs({noName, open, nobody, theirBunker, tall, in39, out41, zz, aa}) do
            table.insert(g_currentMission.placeableSystem.placeables, p)
        end
        m = newMonitor(false)
        -- the monitor itself has a silo spec: it is never an entry
        m.spec_silo = {storages = {makeStorage({[100] = 5}, 1000, {}, 0, 0)}}
        m.getName = function() return "The Monitor" end
        table.insert(g_currentMission.placeableSystem.placeables, m)
        list = entryNames(m)
        cands = StorageMonitor.collectStorageCandidates(m)
        function distOf(name) for _, c in ipairs(cands) do if c.name == name then return c.distance end end end
    """)
    names = L(lua, "list").split("|")
    check("Storage" in names, "STORE-001 a building without a name is called Storage: %s" % names)
    check("The Monitor" not in names, "STORE-001 the monitor itself is never an entry")
    check("Open Silo" in names and "Nobody Silo" in names and "Neighbor Silo" not in names,
          "STORE-002 open to everyone and nobody's storages are taken, another farm's is not: %s" % names)
    check("Their Bunker" not in names, "STORE-002 another farm's bunker silo is no entry")
    check(abs(L(lua, 'distOf("Tall Silo")') - 5) < 1e-6, "STORE-003 the distance is on the ground (x and z)")
    check("Edge Silo" in names and "Beyond Silo" not in names, "STORE-003 only entries within 40 m")
    i_a, i_z = names.index("Ace Silo"), names.index("Zed Silo")
    check(i_a + 1 == i_z, "STORE-003 entries at the same distance by name: %s" % names)
    near = [n for n in names if n not in ("All silos of my farm", "All my productions", "What my productions need", "When to sell",
                                          "Production profit", "Message board")]
    dists = [L(lua, 'distOf("%s")' % n) for n in near]
    check(dists == sorted(dists), "STORE-003 nearest first: %s" % list(zip(near, dists)))
    check(len(names) == len(set(names)), "STORE-004 a storage already in an entry is not listed again: %s" % names)


def test_station_storages():
    lua = rt("""
        g_currentMission.placeableSystem.placeables = {}
        local function st(owner, name, storages, selling)
            local station = {owningPlaceable = owner, rootNode = newNode(5, 0, 0), targetStorages = {}, isSellingPoint = selling}
            if name ~= nil then function station:getName() return name end end
            for _, s in ipairs(storages) do station.targetStorages[s] = s end
            return station
        end
        local modBuilding = placeable("Mod Tank", 7, 0)
        a = st(modBuilding, "Tank Station", {makeStorage({[100] = 10}, 1000, {}, 7, 0)})
        b = st(nil, "Lonely Station", {makeStorage({[100] = 10}, 1000, {}, 9, 0)})
        nodes[b.rootNode] = {9, 0, 0}
        c = st(nil, nil, {makeStorage({[100] = 10}, 1000, {}, 11, 0)})
        nodes[c.rootNode] = {11, 0, 0}
        d = st(placeable("Sell Point", 13, 0), "Sell", {makeStorage({[100] = 10}, 1000, {}, 13, 0)}, true)
        g_currentMission.storageSystem = {getLoadingStations = function() return {} end,
                                          getUnloadingStations = function() return {a, b, c, d} end}
        m = newMonitor(false)
        list = entryNames(m)
    """)
    names = L(lua, "list").split("|")
    check(names[:3] == ["Mod Tank", "Lonely Station", "Storage"],
          "STORE-004 other mods' storages through their stations, named after the building, the station, or Storage: %s" % names)
    check("Sell Point" not in names and "Sell" not in names, "STORE-004 selling points are no entries")


def test_kinds_of_entries():
    lua = rt("""
        g_currentMission.placeableSystem.placeables = {}
        ProductionPoint = {PROD_STATUS = {INACTIVE = 0, RUNNING = 1, MISSING_INPUTS = 2, NO_OUTPUT_SPACE = 3}}
        local function heap(p) p.spec_manureHeap = {manureHeap = {fillTypeIndex = 100, capacity = 1000,
            getFillLevel = function() return 10 end, getOwnerFarmId = function() return 1 end}} end
        heapOnly = placeable("Heap Only", 2, 0) heap(heapOnly)
        heapBunker = placeable("Heap Bunker", 3, 0) heap(heapBunker)
        heapBunker.spec_bunkerSilo = {bunkerSilo = {state = 0, fillLevel = 10, inputFillType = 101, outputFillType = 100}}
        heapProd = placeable("Heap Production", 4, 0) heap(heapProd)
        heapProd.spec_productionPoint = {productionPoint = {storage = makeStorage({[100] = 1, [101] = 1}, nil, {[100] = 10, [101] = 10}, 4, 0),
            productions = {}, activeProductions = {}, inputFillTypeIds = {[100] = true, [101] = true}, outputFillTypeIds = {[101] = true}}}
        penShed = placeable("Pen Shed", 5, 0)
        penShed.spec_husbandryAnimals = {}
        penShed.spec_objectStorage = {numStoredObjects = 0, capacity = 10, objectInfos = {}}
        shed = placeable("Shed", 6, 0)
        shed.spec_objectStorage = {numStoredObjects = 0, capacity = 10, objectInfos = {}}
        silo = placeable("Plain Silo", 7, 0) silo.spec_silo = {storages = {makeStorage({[100] = 5}, 1000, {}, 7, 0)}}
        g_currentMission.placeableSystem.placeables = {heapOnly, heapBunker, heapProd, penShed, shed, silo}
        g_currentMission.storageSystem = {getLoadingStations = function() return {} end, getUnloadingStations = function() return {} end}
        m = newMonitor(false)
        kinds = {}
        for _, c in ipairs(StorageMonitor.collectStorageCandidates(m)) do kinds[c.name] = c.kind end
        roles = nil
        for _, c in ipairs(StorageMonitor.collectStorageCandidates(m)) do if c.name == "Heap Production" then roles = c.roles end end
    """)
    k = L(lua, "kinds")
    check((k["Heap Only"], k["Heap Bunker"], k["Heap Production"], k["Pen Shed"], k["Shed"], k["Plain Silo"])
          == ("manure", "bunker", "production", "husbandry", "objects", "silo"),
          "STORE-005 kinds: production, else pen, else bunker, else shed, else heap, else silo: %s" % dict(k))
    roles = L(lua, "roles")
    check(roles[100] == "in" and roles[101] == "inout", "STORE-007 an input IN, a product that is both IN/OUT: %s" % dict(roles))


def test_beehives_entry():
    lua = rt(R.KINDS2, """
        theirs = placeable("Their Hive", 3, 0, 2) theirs.spec_beehive = {honeyPerHour = 1}
        table.insert(g_currentMission.placeableSystem.placeables, theirs)
        cands = StorageMonitor.collectStorageCandidates(m)
        hiveEntries, hiveDist, hiveCount = 0, nil, nil
        for _, c in ipairs(cands) do
            if c.kind == "beehive" then hiveEntries = hiveEntries + 1 hiveDist = c.distance hiveCount = #c.hives + #c.spawners end
        end
    """)
    check(L(lua, "hiveEntries") == 1 and abs(L(lua, "hiveDist") - 18) < 1e-6 and L(lua, "hiveCount") == 3,
          "STORE-006 one Beehives entry for the farm's 2 hives and pallet spot, as near as the nearest; another farm's hive left out (%s, %s)"
          % (L(lua, "hiveDist"), L(lua, "hiveCount")))


def test_the_one_shown():
    lua = rt("""
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        frame()
        nearest = spec.target.name
        -- picked 5 m from the bakery's spot: still the bakery; 5.1 m: the nearest
        set(m, "pick", {10 + 3, 5 + 4}) m:rescanStorageMonitor() at5 = spec.target.name
        set(m, "pick", {10 + 5.1, 5}) m:rescanStorageMonitor() at51 = spec.target.name
        -- the picked building is gone: the nearest
        set(m, "pick", {10, 5})
        table.remove(g_currentMission.placeableSystem.placeables, 6)
        m:rescanStorageMonitor() gone = spec.target.name
        -- "Always the nearest" forgets the pick
        StorageMonitor.openPick(m) StorageMonitor.openPendingDialog() dialogs[#dialogs].callback(1)
        pickAfter = spec.pick
        -- a new reading of another entry starts at page 1, the same entry keeps its page
        spec.page = 2
        m:rescanStorageMonitor() samePage = spec.page
        table.remove(g_currentMission.placeableSystem.placeables, 2)      -- the multifruit silo is gone
        m:rescanStorageMonitor() otherPage = spec.page otherName = spec.target.name
        -- nothing nearby at all
        g_currentMission.placeableSystem.placeables = {}
        g_currentMission.storageSystem = {getLoadingStations = function() return {} end, getUnloadingStations = function() return {} end}
        m:rescanStorageMonitor() noTarget = spec.target == nil
    """)
    check(L(lua, "nearest") == "Multifruit Silo", "STORE-010 without a pick the nearest entry")
    check(L(lua, "at5") == "Bakery" and L(lua, "at51") == "Multifruit Silo", "STORE-011 a pick within 5 m: %s / %s" % (L(lua, "at5"), L(lua, "at51")))
    check(L(lua, "gone") == "Multifruit Silo", "STORE-011 the picked building is gone: the nearest")
    check(L(lua, "pickAfter") is None, "SET-011 Always the nearest forgets the pick")
    check(L(lua, "samePage") == 2 and L(lua, "otherPage") == 1 and L(lua, "otherName") != "Multifruit Silo",
          "STORE-013 another entry starts at page 1, the same keeps its page (%s, %s)" % (L(lua, "samePage"), L(lua, "otherPage")))
    check(L(lua, "noTarget") is True, "STORE-010 with no entry nearby nothing is shown")


def test_connected_only_accessible():
    lua = rt("""
        theirs = makeStorage({[100] = 999}, 1000, {}, 50, 0, 2)
        local station = next(sMain.loadingStations)
        station.sourceStorages[theirs] = theirs
        m = newMonitor(false)
        set(m, "connected", true) m:rescanStorageMonitor() frame()
        title = m.spec_storageMonitor.target.title
        count = #m.spec_storageMonitor.target.sources
    """)
    check(L(lua, "title") == "Multifruit Silo + 2 connected" and L(lua, "count") == 3,
          "STORE-012 connected storages the farm may see only: %s" % L(lua, "title"))


def test_contents():
    lua = rt("""
        local function info(i) return fillTypes[i] end
        -- 0.5 l of chaff is not listed; a production's output under 1 l is, and not missing
        a = StorageMonitor.buildSnapshot({{storage = makeStorage({[100] = 10, [101] = 0.5}, 1000, {})}}, nil, info)
        b = StorageMonitor.buildSnapshot({{storage = makeStorage({[100] = 0, [101] = 0}, nil, {[100] = 10, [101] = 10})}},
            {[100] = "in", [101] = "out"}, info)
        -- several storages add up; amounts within 0.5 l by name
        addFillType(102, "OAT", "Oat")
        c = StorageMonitor.buildSnapshot({{storage = makeStorage({[100] = 100, [102] = 100.3}, 10000, {})},
                                          {storage = makeStorage({[100] = 50, [1] = 500}, 10000, {})}}, nil, info)
        -- a filling bunker shows its input
        BunkerSilo = {STATE_FILL = 0, STATE_CLOSED = 1, STATE_FERMENTED = 2, STATE_DRAIN = 3}
        d = StorageMonitor.buildSnapshot({{bunker = {state = 0, fillLevel = 777, inputFillType = 101, outputFillType = 100}}}, nil, info)
        e = StorageMonitor.buildSnapshot({{bunker = {state = 3, fillLevel = 5, inputFillType = 101, outputFillType = 100}}}, nil, info)
        f2 = StorageMonitor.buildSnapshot({{bunker = {state = 2, fillLevel = 5, inputFillType = 101, outputFillType = 100}}}, nil, info)
        -- a heap without a capacity field: its getCapacity
        h = StorageMonitor.buildSnapshot({{heap = {fillTypeIndex = 100, getFillLevel = function() return 40 end,
            getCapacity = function() return 400 end}}}, nil, info)
        -- a pen's food with its capacity shared
        food = StorageMonitor.buildSnapshot({{levels = {[100] = 300, [101] = 100}, capacity = 1000}}, nil, info)
        function titles(s) local t = {} for _, it in ipairs(s.items) do table.insert(t, it.title .. "=" .. it.level) end return table.concat(t, ",") end
    """)
    check(L(lua, "titles(a)") == "Wheat=10", "STORE-031 products under 1 l are not listed: %s" % L(lua, "titles(a)"))
    check(L(lua, "#b.items") == 2 and L(lua, "b.items[1].missing ~= b.items[2].missing")
          and L(lua, "(b.items[1].role == 'in') == b.items[1].missing"),
          "STORE-031 a production's products are always listed, an empty input is missing, an output is not")
    check(L(lua, "titles(c)") == "Type 1=500,Wheat=150,Oat=100.3", "STORE-032 biggest first, added up, close amounts by name: %s" % L(lua, "titles(c)"))
    check(L(lua, "titles(d)") == "Chaff=777" and L(lua, "titles(e)") == "Wheat=5" and L(lua, "titles(f2)") == "Wheat=5",
          "STORE-035 a filling bunker shows its input, a fermented or emptied one its output")
    check(L(lua, "h.capacity") == 400 and L(lua, "h.items[1].percent") == 10, "STORE-036 a heap's getCapacity when it has no capacity field")
    check(L(lua, "food.capacity") == 1000 and L(lua, "food.used") == 400 and L(lua, "food.items[1].capacity") == 1000,
          "STORE-037 a pen's food shares its food capacity")
    # STORE-037: the pen's food is part of a pen's contents
    lua2 = rt("""
        g_currentMission.placeableSystem.placeables = {}
        g_currentMission.storageSystem = {getLoadingStations = function() return {} end, getUnloadingStations = function() return {} end}
        barn = placeable("Barn", 5, 0)
        barn.spec_husbandryAnimals = {}
        barn.spec_husbandry = {storage = makeStorage({[100] = 10}, 1000, {}, 5, 0)}
        barn.spec_husbandryFood = {fillLevels = {[101] = 250}, capacity = 2000}
        table.insert(g_currentMission.placeableSystem.placeables, barn)
        m = newMonitor(false) frame()
        snap = m.spec_storageMonitor.snapshot
    """)
    check(L(lua2, "snap.used") == 260 and L(lua2, "snap.capacity") == 3000, "STORE-037 the pen's food is in its contents (%s of %s)"
          % (L(lua2, "snap.used"), L(lua2, "snap.capacity")))


def test_all_silos():
    lua = rt("""
        m = newMonitor(false)
        pickName(m, "All silos of my farm")
        t = m.spec_storageMonitor.target
        n = #t.sources
        used = m.spec_storageMonitor.snapshot.used
    """)
    # main + near + far extension + the far silo at 300 m; not the bakery, not the other farm's silo
    check(L(lua, "n") == 4 and L(lua, "used") == 600000 + 1000 + 100000 + 21 + 5000 + 7,
          "STORE-038 all silos of the farm wherever they stand, not productions (%s sources, %s l)" % (L(lua, "n"), L(lua, "used")))


def test_colors_of_products():
    lua = rt("""
        wheat = StorageMonitor.colorForName("WHEAT")
        a = StorageMonitor.colorForName("SOME_MOD_FILL")
        inPalette = false
        for _, c in ipairs(StorageMonitor.PALETTE) do if c == a then inPalette = true end end
    """)
    w = list(L(lua, "wheat").values())
    check(w == [0.93, 0.76, 0.33], "STORE-039 wheat has its fixed color: %s" % w)
    check(L(lua, "inPalette") and L(lua, "#StorageMonitor.PALETTE") == 12, "STORE-039 another product gets one of 12 colors")
    seen = set()
    for i in range(40):
        seen.add(tuple(L(lua, 'StorageMonitor.colorForName("MODFILL_%d")' % i).values()))
    check(len(seen) > 6, "STORE-039 the color is picked by the name (%d different of 40)" % len(seen))


# ---------------------------------------------------------------------------------------------------------------
# DISP: the screen
# ---------------------------------------------------------------------------------------------------------------

def test_header():
    lua = rt("""
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        frame()
        h = T("MULTIFRUIT SILO")
        clock = T("14:05")
        set(m, "title", "a very long title that will never fit into the header of this screen at all")
        frame()
        long = drawn[1].text
        longW = getText3DWidth(0.050 * SCALE, long) / SCALE
        set(m, "slides", {{4, 0}}) set(m, "slideTime", 2) frame()
        slideW = getText3DWidth(0.050 * SCALE, drawn[1].text) / SCALE
        oneSlide = TP("1/") == nil
        set(m, "slides", {{4, 0}, {30, 0}}) frame()
        counter = T("1/2")
        for i = 1, 300 do frame() end      -- 4.8 of 10 s
        slideBar = barsAt(0.099, 0.101, "headAccent", 0.6)
        set(m, "title", "") set(m, "slideTime", 1) set(m, "slides", {})
        g_currentMission.placeableSystem.placeables = {}
        g_currentMission.storageSystem = {getLoadingStations = function() return {} end, getUnloadingStations = function() return {} end}
        StorageMonitor.FARM_SCREENS = {}
        m:rescanStorageMonitor() frame()
        searching = T("SEARCHING FOR A STORAGE...")
        noStorage = T("No storage nearby")
    """)
    g = lua.globals()
    h = g.h
    check(h is not None and h.bold and abs(h.size / 1.5 - 0.050) < 1e-9 and lua.eval("isColor(h, C('headText'))"),
          "DISP-001 the entry's title in capitals, bold, size 0.050, header text color")
    check(g.clock is not None and lua.eval("isColor(clock, C('headAccent'))") and g.clock.align == 2,
          "DISP-002 the in-game time HH:MM top right in the header accent color")
    check(g.long.endswith("..") and g.longW <= 1.20 + 1e-9 and g.longW > 1.08,
          "DISP-001 the own title, shortened with .. to 1.20: %s (%.3f)" % (g.long, g.longW))
    check(g.slideW <= 1.08 + 1e-9, "DISP-001 during a slideshow the title fits 1.08 (%.3f)" % g.slideW)
    check(g.oneSlide, "DISP-003 a slideshow of one screen shows no counter")
    check(g.counter is not None and lua.eval("isColor(counter, C('headAccent'))"), "DISP-003 the slideshow counter 1/2")
    bars = list(g.slideBar.values())
    check(len(bars) == 1 and abs(bars[0].u1 - 1.6 * 4800 / 10000) < 0.01 and abs(bars[0].v1 - 0.104) < 1e-6,
          "DISP-003 the bar under the header fills up to the next screen: %s" % [(b.u0, b.u1) for b in bars])
    check(g.searching is not None and g.noStorage is not None, "DISP-001 DISP-010 without an entry: searching, and No storage nearby")


def test_reading_and_empty():
    lua = rt("""
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        frame()
        spec.snapshot = nil
        drawn = {}
        for _, l in ipairs(listeners) do l:draw() end
        reading = T("Reading...")
        -- an empty silo: Empty
        sNear.fillLevels = {}
        StorageMonitor.refreshStorageMonitorData(m) frame()
        empty = T("Empty")
    """)
    check(L(lua, "reading") is not None, "DISP-010 an entry not read yet says Reading...")
    check(L(lua, "empty") is not None, "DISP-011 an empty list says Empty")


def test_list_sizes():
    lua = rt("""
        out = {}
        for _, n in ipairs({1, 5, 9, 10, 22, 23, 42, 43, 84, 85}) do
            local l = StorageMonitor.computeListLayout(n)
            table.insert(out, {n = n, cols = l.cols, pages = l.pages, rowH = l.rowH, size = l.size, perPage = l.perPage})
        end
    """)
    rows = list(L(lua, "out").values())
    cols = {r.n: r.cols for r in rows}
    check(cols[1] == 1 and cols[9] == 1 and cols[10] == 2 and cols[22] == 2 and cols[23] == 3 and cols[42] == 3,
          "DISP-020 1 to 9 one column, 10 to 22 two, 23 to 42 three: %s" % cols)
    check(all(r.pages == 1 for r in rows if r.n <= 42) and {r.n: r.pages for r in rows if r.n > 42} == {43: 2, 84: 2, 85: 3}
          and all(r.perPage == 42 for r in rows if r.n > 42), "DISP-020 beyond 42 pages of 42")
    check(all(r.rowH <= 0.072 + 1e-9 and abs(r.size - r.rowH * 0.62) < 1e-9 and r.size >= 0.018 - 1e-9 for r in rows),
          "DISP-020 rows at most 0.072 high, text 0.62 of a row, never under 0.018")


PROD_WORLD = r"""
ProductionPoint = {PROD_STATUS = {INACTIVE = 0, RUNNING = 1, MISSING_INPUTS = 2, NO_OUTPUT_SPACE = 3}}
-- the bakery: wheat in (300 l of 1,000), chaff out (50 l), a missing input
addFillType(103, "SUGAR", "Sugar")
local pp = bakery.spec_productionPoint.productionPoint
pp.storage.fillLevels[103] = 0
pp.storage.capacities[103] = 1000
pp.inputFillTypeIds = {[101] = true, [103] = true}
pp.outputFillTypeIds = {[100] = true, [101] = true}
pp.productions, pp.activeProductions = {}, {}
m = newMonitor(false)
spec = m.spec_storageMonitor
"""


def test_one_column_list():
    lua = rt(PROD_WORLD, """
        pickName(m, "Bakery")
        heads = {T("PRODUCT"), T("FILL"), T("AMOUNT"), T("%")}
        inTag = T("IN")
        ioTag = T("IN/OUT")
        outTag = T("OUT")
        sugar = T("0 l")
        wheatPct = T("30%")
        -- the bars: wheat 300 of 1,000 l
        local list = barList()
        fill = nil
        for _, b in ipairs(list) do
            if math.abs(b.u0 - 0.700) < 1e-6 and isColor(b, StorageMonitor.colorForName("WHEAT")) then fill = b end
        end
    """)
    g = lua.globals()
    check(all(h is not None for h in g.heads.values()), "DISP-021 one column: heads PRODUCT, FILL, AMOUNT and %")
    check(g.inTag is not None and lua.eval("isColor(inTag, C('input'))") and g.ioTag is not None and lua.eval("isColor(ioTag, C('output'))"),
          "DISP-021 IN in the input color, IN/OUT in the output color")
    check(g.outTag is not None and lua.eval("isColor(outTag, C('output'))"), "DISP-021 OUT in the output color")
    check(g.sugar is not None and lua.eval("isColor(sugar, C('full'))"), "DISP-023 the amount of a missing input is red")
    check(g.wheatPct is not None and lua.eval("isColor(wheatPct, StorageMonitor.colorForName('WHEAT'))"),
          "DISP-023 the percent of the product's own capacity, in its color")
    check(g.fill is not None and abs((g.fill.u1 - 0.700) - (1.170 - 0.700) * 0.3) < 1e-6,
          "DISP-023 the fill bar is the product's share of its own capacity")


def test_columns_list():
    lua = rt(PROD_WORLD, """
        for i = 1, 12 do pp = bakery.spec_productionPoint.productionPoint pp.storage.fillLevels[i] = i * 10 pp.storage.capacities[i] = 1000 end
        bakery.spec_productionPoint.productionPoint.inputFillTypeIds[1] = true
        pickName(m, "Bakery")
        layout = spec.layout
        local n = 0
        for _, d in ipairs(drawn) do if d.text == "PRODUCT" then n = n + 1 end end
        productHeads = n
        -- the line between the columns, and the stripe of a production's product
        separators = 0
        stripes = 0
        for _, b in ipairs(barList()) do
            if math.abs((b.u1 - b.u0) - 0.003) < 1e-6 and isColor(b, C("track")) then separators = separators + 1 end
            if math.abs((b.u1 - b.u0) - 0.006) < 1e-6 and (isColor(b, C("input")) or isColor(b, C("output"))) then stripes = stripes + 1 end
        end
        -- a product without its own capacity: its share of everything stored
        sNear.fillLevels = {[100] = 750, [101] = 250}
        sNear.capacity = nil
        sNear.capacities = {}
        set(m, "pick", nil) m:rescanStorageMonitor() frame()
        share = T("75%")
    """)
    g = lua.globals()
    check(g.layout.cols == 2 and g.productHeads == 2 and g.separators == 1,
          "DISP-022 two columns: heads over each, a line between (%s, %s)" % (g.productHeads, g.separators))
    # wheat (out), chaff (in and out), sugar and FT1 (in) have roles; FT2 to FT12 have none
    check(g.stripes == 4, "DISP-022 a stripe in the role's color left of each production product (%d)" % g.stripes)
    check(g.share is not None, "DISP-023 without a capacity the percent is the share of everything stored")


def test_names_shortened_once():
    lua = rt("""
        addFillType(100, "WHEAT", "Wheat of a very long and quite unusual name that does not fit")
        m = newMonitor(false)
        frame()
        long = nil
        for _, d in ipairs(drawn) do if string.sub(d.text, 1, 5) == "Wheat" then long = d.text end end
        widthCalls = 0
        frame()
        again = widthCalls
        StorageMonitor.refreshStorageMonitorData(m)
        widthCalls = 0
        frame()
        afterRead = widthCalls
    """)
    g = lua.globals()
    check(g.long is not None and g.long.endswith("..") and len(g.long) < 60, "DISP-024 a long name is shortened with ..: %s" % g.long)
    check(g.again == 0 and g.afterRead > 0, "DISP-024 names are measured once per reading, not every frame (%d, %d)" % (g.again, g.afterRead))


def test_pages():
    lua = rt("""
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        local levels = {}
        for i = 1, 60 do levels[i] = i * 1000 end
        sNear.fillLevels = levels
        sNear.capacity = 100000000
        StorageMonitor.refreshStorageMonitorData(m)
        frame()
        p0 = spec.page
        for i = 1, 497 do frame() end           -- 498 x 16 ms = 7.97 s
        p1 = spec.page
        frame() frame()                         -- 8.0 s
        p2 = spec.page
        for i = 1, 100 do frame() end
        pageText = T("PAGE 2/2")
        local timer = barsAt(0.961, 0.963, "accent")
        timerBars = #timer
        -- held: amber
        StorageMonitor.scrollStorageMonitor(m, 1)
        for i = 1, 200 do frame() end
        held = #barsAt(0.961, 0.963, "warn")
        -- an alert in the footer: no timer bar
        set(m, "fullAt", 50)
        sNear.capacity = 2000000
        StorageMonitor.refreshStorageMonitorData(m) frame()
        alerting = #m.spec_storageMonitor.alertList
        withAlert = #barsAt(0.961, 0.963) == 0 and TP("PAGE ") ~= nil
        -- fewer pages after a reading: back to page 1
        spec.page = 2
        sNear.fillLevels = {[100] = 5}
        StorageMonitor.refreshStorageMonitorData(m)
        back = spec.page
    """)
    g = lua.globals()
    check(g.p0 == 1 and g.p1 == 1 and g.p2 == 2, "DISP-030 the pages turn every 8 seconds (%s %s %s)" % (g.p0, g.p1, g.p2))
    check(g.pageText is not None and g.pageText.align == 2 and g.timerBars == 1, "DISP-030 PAGE n/count bottom right with an accent timer bar")
    check(g.held == 1, "DISP-030 KEY-011 the timer bar is amber while the pages are held")
    check(g.alerting > 0 and g.withAlert, "DISP-030 with an alert in the footer the timer bar is left out")
    check(g.back == 1, "DISP-031 a reading with fewer pages goes back to page 1")


def test_single_big():
    lua = rt("""
        local p = {getName = function() return "Grain Elevator" end}
        local st = {owningPlaceable = p, isSellingPoint = true, acceptedFillTypes = {[100] = true}}
        function st:getEffectiveFillTypePrice(ft) return 0.5 end
        g_currentMission.storageSystem.getUnloadingStations = function() return {st} end
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        set(m, "only", {"WHEAT"}) m:rescanStorageMonitor() frame()
        title = T("WHEAT")
        amount = T("100000 l")
        pct = T("10%")
        free = T("FREE  900000 l")
        worth = T("Worth $50,000 at Grain Elevator")
        bar = #barsAt(0.654, 0.656)
        -- rising: the rate and when it is full
        local env = g_currentMission.environment
        env.dayTime, env.currentDay = 8 * 3600000, 3
        StorageMonitor.refreshStorageMonitorData(m)
        sNear.fillLevels[100] = 200000
        env.dayTime = 9 * 3600000
        StorageMonitor.refreshStorageMonitorData(m) frame()
        rate = TP("+100000 l/h")
        -- a shed: the count
        spec.snapshot.countMode = true
        spec.snapshot.single.count = 18
        frame()
        count = T("18x")
        -- the product isn't there: no big view
        set(m, "only", {"BARLEY"}) m:rescanStorageMonitor() frame()
        none = spec.snapshot.single == nil
    """)
    g = lua.globals()
    check(g.title is not None and g.amount is not None, "DISP-040 the product's name in capitals and its amount")
    check(g.pct is not None and lua.eval("isColor(pct, C('ok'))"), "DISP-040 its percent in the level's color")
    check(g.free is not None and lua.eval("isColor(free, C('ok'))"), "DISP-040 FREE <room> when it doesn't change")
    check(g.worth is not None, "DISP-040 Worth <money> at <station>")
    check(g.bar >= 1, "DISP-040 a bar")
    check(g.rate is not None and "FULL IN 8.0 h" in g.rate.text and lua.eval("isColor(rate, C('accent'))"),
          "DISP-040 the rate with FULL IN: %s" % (g.rate and g.rate.text))
    check(g.count is not None, "DISP-040 a shed shows <n>x")
    check(g.none, "SET-034 DISP-040 a picked product that isn't there is not shown big")


def test_bars():
    lua = rt("""
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        frame()
        list = barList()
        zs = true
        for _, b in ipairs(list) do if math.abs(b.z - 0.004) > 1e-9 then zs = false end end
        wheatBar = nil
        for _, b in ipairs(list) do if isColor(b, StorageMonitor.colorForName("WHEAT")) then wheatBar = b end end
        before = #spec.faces[1].bars
        -- fewer products: the copies not used are hidden
        sNear.fillLevels = {[100] = 5}
        StorageMonitor.refreshStorageMonitorData(m) frame()
        visible = #barList()
        made = #spec.faces[1].bars
    """)
    g = lua.globals()
    check(g.zs, "DISP-050 bars are 4 mm in front of the glass")
    check(g.wheatBar is not None, "DISP-050 a bar glows in its color x 0.2 at normal brightness")
    check(g.made == g.before and g.visible < g.made, "DISP-050 copies a frame doesn't use are hidden (%d of %d)" % (g.visible, g.made))


def test_icons():
    lua = rt("""
        local fail = {}
        local realDerive = setMaterialDiffuseMapFromFile
        function setMaterialDiffuseMapFromFile(m, path, a, b, c)
            if fail[path] then return 0 end
            return realDerive(m, path, a, b, c)
        end
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        frame()
        local icons = 0
        tint = nil
        for n, sh in pairs(shapes) do if sh.visible and nodeMaterial[n] ~= nil then icons = icons + 1 tint = sh.color end end
        iconCount = icons
        made1 = #materials
        frame()
        made2 = #materials
        -- an image that doesn't load: logged once, a color square from then on
        fillTypes[101].hudOverlayFilename = "broken.png"
        fail["broken.png"] = true
        logs = {}
        StorageMonitor.refreshStorageMonitorData(m) frame() frame()
        local n = 0
        for _, l in ipairs(logs) do if string.find(l, "icon broken.png not loaded", 1, true) then n = n + 1 end end
        logged = n
        square = false
        for _, b in ipairs(barList()) do if isColor(b, StorageMonitor.colorForName("CHAFF")) and math.abs((b.u1 - b.u0) - (b.v1 - b.v0)) < 1e-6 then square = true end end
    """)
    g = lua.globals()
    tint = list(g.tint.values())
    w = [0.93 * 0.2, 0.76 * 0.2, 0.33 * 0.2]
    check(g.iconCount == 1 and all(abs(a - b) < 1e-6 for a, b in zip(tint, w)), "DISP-051 the product's HUD image tinted in its color")
    check(g.made2 == g.made1, "DISP-051 a copy gets a new material only when its image changes")
    check(g.logged == 1 and g.square, "DISP-051 an image that doesn't load is logged once and shows the color square")


def test_themes():
    lua = rt("""
        m = newMonitor(false, true)
        spec = m.spec_storageMonitor
        firstGlass = nodeMaterial[spec.faces[1].glassNode]
        textures = {}
        for _, i in ipairs({2, 3, 4, 1}) do
            set(m, "theme", i)
            textures[i] = materials[nodeMaterial[spec.faces[1].glassNode]].texture .. "|" .. materials[nodeMaterial[spec.faces[2].glassNode]].texture
        end
        themeNames = {}
        for i, t in ipairs(StorageMonitor.THEMES) do themeNames[i] = t.fallback end
        -- a texture that doesn't load: logged once per theme
        local realDerive = setMaterialDiffuseMapFromFile
        function setMaterialDiffuseMapFromFile(mat, path, x, y, z)
            if string.find(path, "textures/screen_", 1, true) then return 0 end
            return realDerive(mat, path, x, y, z)
        end
        logs = {}
        set(m, "theme", 2) frame() frame() set(m, "theme", 2)
        set(m, "theme", 3) frame() set(m, "theme", 2) frame() set(m, "theme", 3) frame()
        local other = newMonitor(false, true)
        set(other, "theme", 2) frame()
        setMaterialDiffuseMapFromFile = realDerive
        warn = 0
        for _, l in ipairs(logs) do if string.find(l, "theme texture", 1, true) then warn = warn + 1 end end
        -- daylight: percent and icons in the text color
        sNear.fillLevels = {[100] = 500000}
        set(m, "theme", 4) frame()
        pct = TV("50%", 0.4)
        dayIcon = nil
        for n, sh in pairs(shapes) do if sh.visible and nodeMaterial[n] ~= nil then dayIcon = sh.color end end
        set(m, "theme", 1) frame()
        nightPct = TV("50%", 0.4)
    """)
    g = lua.globals()
    check(g.firstGlass is None, "DISP-060 a new monitor in Night blue keeps the model's own texture")
    tex = list(g.textures.values())
    want = ["screen_night", "screen_field", "screen_amber", "screen_light"]
    check(all(t.count("textures/%s.dds" % w) == 2 for t, w in zip(tex, want)), "DISP-060 each theme's texture on every glass: %s" % tex)
    check(list(g.themeNames.values()) == ["Night blue", "Green", "Amber terminal", "Daylight"], "DISP-060 the four themes")
    check(g.warn == 2, "DISP-060 a texture that doesn't load is logged once for the game: not every frame, not per glass, "
          "not when its theme is picked again (2 textures, %d lines)" % g.warn)
    check(lua.eval("isColor(pct, StorageMonitor.THEMES[4].colors.text)"), "DISP-061 Daylight: the percent in the text color")
    dc = list(g.dayIcon.values())
    lt = lua.eval("StorageMonitor.THEMES[4].colors.text")
    check(all(abs(a - b * 0.2) < 1e-6 for a, b in zip(dc, [lt[1], lt[2], lt[3]])), "DISP-061 Daylight: icons in the text color")
    check(lua.eval("isColor(nightPct, StorageMonitor.colorForName('WHEAT'))"), "DISP-061 other themes: the product's color")


def test_brightness():
    lua = rt("""
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        out = {}
        for i = 1, 5 do
            set(m, "brightness", i) frame()
            local d = T("14:05")
            out[i] = {glow = shaderParams[spec.glassNode].lightControl[1], text = d.r / C("headAccent")[1],
                      factor = StorageMonitor.BRIGHTNESS[i].factor}
        end
        names = {}
        for i, b in ipairs(StorageMonitor.BRIGHTNESS) do names[i] = b.fallback end
    """)
    rows = list(lua.eval("out").values())
    check([r.factor for r in rows] == [0.4, 0.7, 1.0, 1.5, 2.2], "DISP-062 five brightness levels")
    check(all(abs(r.glow - 0.25 * r.factor) < 1e-9 for r in rows), "DISP-062 the glass's lightControl is 0.25 x the factor")
    check(all(abs(r.text - min(1, 0.45 + 0.55 * r.factor)) < 1e-6 for r in rows),
          "DISP-062 text at 0.45 + 0.55 x the factor, at most full: %s" % [round(r.text, 3) for r in rows])
    check(list(lua.eval("names").values()) == ["Very dim", "Dim", "Normal", "Bright", "Very bright"], "SET-020 the brightness names")


def test_level_colors():
    lua = rt("""
        StorageMonitor.fullAt = 90
        a = StorageMonitor.levelColor(90) == C("full") and StorageMonitor.levelColor(89) == C("warn")
            and StorageMonitor.levelColor(75) == C("warn") and StorageMonitor.levelColor(74) == C("ok")
        m = newMonitor(false)
        defaultAt = m.spec_storageMonitor.fullAt
    """)
    check(lua.eval("a") and lua.eval("defaultAt") == 90, "DISP-063 red from 90 %, amber from 75 %, green under (default 90)")


def test_numbers():
    lua = rt("""
        g_i18n.formatMoney = nil
        noMoney = StorageMonitor.formatMoney(1234.4) .. "|" .. StorageMonitor.formatMoney(-1234)
        gameVol = StorageMonitor.formatVolume(1234.6)
        g_i18n.formatMoney = function(self, v, d, a, b) return "EUR " .. v end
        gameMoney = StorageMonitor.formatMoney(-50)
        g_i18n.formatVolume = nil
        noVol = StorageMonitor.formatVolume(1234567)
        short = StorageMonitor.shortNumber(950) .. "|" .. StorageMonitor.shortNumber(1234) .. "|" .. StorageMonitor.shortNumber(12345)
            .. "|" .. StorageMonitor.shortNumber(2500000) .. "|" .. StorageMonitor.shortNumber(-1500)
    """)
    g = lua.globals()
    check(g.noMoney == "$1,234|-$1,234", "DISP-070 money without the game's format: %s" % g.noMoney)
    check(g.gameMoney == "-EUR 50", "DISP-070 money in the game's format with - in front: %s" % g.gameMoney)
    check(g.gameVol == "1235 l" and g.noVol == "1,234,567 l", "DISP-070 volumes: %s, %s" % (g.gameVol, g.noVol))
    check(g.short == "950|1.2k|12k|2.5M|-1.5k", "DISP-070 short numbers: %s" % g.short)


def test_server_draws_nothing():
    lua = rt("""
        m = newMonitor(false)
        g_currentMission.getIsClient = function() return false end
        frame()
        n = #drawn
        bars = #barList()
        updated = m.spec_storageMonitor.snapshot == nil
    """)
    check(lua.eval("n") == 0 and lua.eval("bars") == 0 and lua.eval("updated"), "DISP-080 a dedicated server draws and reads nothing")


def test_reading_distance():
    lua = rt("""
        m = newMonitor("ground")
        nodes[camera] = {0, 2, 50}
        frame()
        at50 = #drawn
        set(m, "size", 4.8)
        m.spec_storageMonitor.frame = nil
        frame()
        bigAt50 = #drawn
        -- 1 cm in front: not drawn; 3 cm: drawn
        set(m, "size", 2.4)
        nodes[camera] = {0, 2, 0.01} frame() near1 = #drawn
        nodes[camera] = {0, 2, 0.03} frame() near3 = #drawn
    """)
    g = lua.globals()
    check(g.at50 == 0 and g.bigAt50 > 0, "DISP-081 MOUNT-004 the reading distance grows with a bigger screen (%d, %d)" % (g.at50, g.bigAt50))
    check(g.near1 == 0 and g.near3 > 0, "DISP-081 more than 2 cm in front of the face")


def test_text_state():
    lua = rt("""
        m = newMonitor(false)
        frame()
        local n = #textCalls
        last = {}
        for i = n - 3, n do table.insert(last, textCalls[i]) end
    """)
    last = [list(x.values()) for x in lua.eval("last").values()]
    check(last[0] == ["color", 1, 1, 1, 1] and last[1] == ["align", 0] and last[2] == ["bold", False],
          "DISP-083 after a monitor the text color, alignment and boldness are the game's again: %s" % last)


def test_read_intervals():
    lua = rt("""
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        reads, scans = 0, 0
        local realRead = StorageMonitor.refreshStorageMonitorData
        StorageMonitor.refreshStorageMonitorData = function(...) reads = reads + 1 return realRead(...) end
        local realScan = StorageMonitor.rescanStorageMonitor
        StorageMonitor.rescanStorageMonitor = function(...) scans = scans + 1 return realScan(...) end
        m.rescanStorageMonitor = StorageMonitor.rescanStorageMonitor
        local function run(seconds) for i = 1, seconds * 20 do for _, l in ipairs(listeners) do l:update(50) end end end
        run(0.05) firstScans = scans
        -- beyond half the reading distance (45 m): every 2.5 s; a scan every 15 s
        nodes[camera] = {0, 2, 30}
        reads, scans = 0, 0 run(30) midReads, nearScans = reads, scans
        -- far away: a look every 120 s
        nodes[camera] = {0, 2, 300}
        reads, scans = 0, 0 run(240) farScans = scans
    """)
    g = lua.globals()
    check(g.firstScans == 1, "DISP-084 a monitor looks for storages on its first update")
    check(11 <= g.midReads <= 12, "DISP-084 every 2.5 s beyond half the reading distance (%d in 30 s)" % g.midReads)
    check(g.nearScans == 2, "DISP-084 a look for storages every 15 s nearby (%d in 30 s)" % g.nearScans)
    check(g.farScans == 2, "DISP-084 every 120 s when nobody is near (%d in 240 s)" % g.farScans)


def test_draw_error_resets_text():
    lua = rt("""
        m = newMonitor(false)
        local realDraw = StorageMonitor.drawStorageMonitor
        StorageMonitor.drawStorageMonitor = function(monitor, face) setTextColor(1, 0, 0, 1) error("boom") end
        pcall(frame)
        StorageMonitor.drawStorageMonitor = realDraw
        textCalls = {}
        calls.depth = {}
        for _, l in ipairs(listeners) do l:draw() end
        first = textCalls[1]
        depthOff = calls.depth[1]
    """)
    first = list(lua.eval("first").values())
    check(first == ["color", 1, 1, 1, 1] and lua.eval("depthOff") is False,
          "DISP-085 after an error while drawing the depth test is off and the text state is the game's again: %s" % first)


# ---------------------------------------------------------------------------------------------------------------
# KIND: the top panels of single buildings
# ---------------------------------------------------------------------------------------------------------------

def test_capacity_panel():
    lua = rt("""
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        sNear.fillLevels = {[100] = 600000, [101] = 300000}
        StorageMonitor.refreshStorageMonitorData(m) frame()
        cap = T("CAPACITY")
        pct = T("90%")
        used = T("USED  900000 l")
        total = T("TOTAL  1000000 l")
        free = T("FREE  100000 l")
        products = T("2 PRODUCTS")
        -- the stacked bar: wheat then chaff then the free room, then the thin level bar
        local row = barsAt(0.234, 0.236)
        stack = {}
        for _, b in ipairs(row) do table.insert(stack, {u0 = b.u0, u1 = b.u1, wheat = isColor(b, StorageMonitor.colorForName("WHEAT")),
            chaff = isColor(b, StorageMonitor.colorForName("CHAFF")), free = isColor(b, C("stackFree"))}) end
        level = barsAt(0.288, 0.290, "full")
        -- no capacity: --
        sNear.capacity = nil sNear.capacities = {}
        StorageMonitor.refreshStorageMonitorData(m) frame()
        dash = T("--")
        noTotal = TP("TOTAL") == nil
    """)
    g = lua.globals()
    check(g.cap is not None and g.pct is not None and lua.eval("isColor(pct, C('full'))") and abs(g.pct.size / 1.5 - 0.125) < 1e-9,
          "KIND-001 CAPACITY and the percent big in the level's color")
    check(g.used is not None and g.total is not None and g.free is not None and lua.eval("isColor(free, C('ok'))"),
          "KIND-001 USED, TOTAL and FREE in green")
    check(g.dash is not None and g.noTotal, "KIND-001 without a capacity -- and no TOTAL")
    st = list(g.stack.values())
    check(len(st) == 3 and st[0].wheat and st[1].chaff and st[2].free
          and abs((st[0].u1 - st[0].u0) - 1.11 * 0.6) < 1e-6 and abs((st[1].u1 - st[1].u0) - 1.11 * 0.3) < 1e-6,
          "KIND-002 a piece per product in its color and order, scaled to the capacity, then the free room")
    lv = list(g.level.values())
    check(len(lv) == 1 and abs((lv[0].u1 - lv[0].u0) - 1.11 * 0.9) < 1e-6, "KIND-002 the thin level bar in the level's color")
    check(g.products is not None, "KIND-003 without a rate: <n> PRODUCTS")


def test_capacity_rates():
    lua = rt("""
        local env = g_currentMission.environment
        env.dayTime, env.currentDay = 8 * 3600000, 3
        m = newMonitor(false)
        frame()
        sNear.fillLevels[100] = sNear.fillLevels[100] - 2000
        env.dayTime = 9 * 3600000
        StorageMonitor.refreshStorageMonitorData(m) frame()
        falling = TP("-2000 l/h")
        sNear.fillLevels[100] = 10000
        env.dayTime = 9.5 * 3600000
        StorageMonitor.refreshStorageMonitorData(m) frame()
        soon = TP("-")
        for _, d in ipairs(drawn) do if string.find(d.text, "EMPTY IN", 1, true) then soon = d end end
    """)
    g = lua.globals()
    check(g.falling is not None and "EMPTY IN" in g.falling.text and lua.eval("isColor(falling, C('warn'))"),
          "KIND-003 falling: the rate and EMPTY IN in amber: %s" % (g.falling and g.falling.text))
    check(g.soon is not None and lua.eval("isColor(soon, C('full'))"), "KIND-003 under 6 h left: red (%s)" % (g.soon and g.soon.text))


def test_production_panel():
    lua = rt(R.KINDS, """
        ProductionPoint.PROD_STATUS_TO_L10N = {[1] = "ui_production_running"}
        g_i18n.hasText = function(self, k) return k == "ui_production_running" end
        g_i18n.getText = function(self, k) return "Producing" end
        g_fillTypeManager.getFillTypeTitleByIndex = function(self, i) return fillTypes[i].title end
        local pp = bakery.spec_productionPoint.productionPoint
        local noName = {id = "x1", status = 1, primaryProductFillType = 112}
        local noNameNoProduct = {id = "x2", status = 1}
        local more = {}
        for i = 1, 5 do more[i] = {id = "m" .. i, name = "More " .. i, status = 1} end
        pp.productions = {pp.productions[1], pp.productions[2], pp.productions[3], noName, noNameNoProduct, more[1], more[2], more[3]}
        pp.activeProductions = {pp.productions[1], pp.productions[2], noName, noNameNoProduct, more[1], more[2], more[3]}
        show("Bakery")
        spec = m.spec_storageMonitor
        local lines = spec.snapshot.panel.lines
        lineNames, lineTexts = {}, {}
        for i, l in ipairs(lines) do lineNames[i] = l.name lineTexts[i] = l.text end
        running = T("RUNNING")
        count = T("6/8")
        moreText = T("+3 more")
        squares = 0
        for _, b in ipairs(barList()) do
            if math.abs((b.u1 - b.u0) - 0.016) < 1e-6 and math.abs((b.v1 - b.v0) - 0.016) < 1e-6 then squares = squares + 1 end
        end
        -- all run: green; none: red
        for _, p in ipairs(pp.productions) do p.status = 1 end
        pp.activeProductions = pp.productions
        StorageMonitor.refreshStorageMonitorData(m) frame()
        allRun = T("8/8")
        for _, p in ipairs(pp.productions) do p.status = 2 end
        StorageMonitor.refreshStorageMonitorData(m) frame()
        noneRun = T("0/8")
    """)
    g = lua.globals()
    names = list(g.lineNames.values())
    check(names[3] == "Cake" and names[4] == "x2", "KIND-010 a line is named by its name, else its main product, else its id: %s" % names)
    texts_ = list(g.lineTexts.values())
    check(texts_[0] == "Producing" and texts_[1] == "Missing inputs" and texts_[2] == "Off",
          "KIND-010 the game's own status text when it has one: %s" % texts_)
    check(g.running is not None and g.count is not None and lua.eval("isColor(count, C('warn'))"), "KIND-011 RUNNING 6/8 in amber when some run")
    check(lua.eval("isColor(allRun, C('ok'))") and lua.eval("isColor(noneRun, C('full'))"), "KIND-011 green when all run, red when none")
    check(g.moreText is not None and g.squares == 5, "KIND-011 six places in two columns, the sixth +<n> more (%d squares)" % g.squares)


def test_production_runs_out():
    lua = rt(R.KINDS, """
        local env = g_currentMission.environment
        env.dayTime, env.currentDay = 8 * 3600000, 3
        local pp = bakery.spec_productionPoint.productionPoint
        pp.storage.fillLevels[110] = 10000
        show("Bakery")
        pp.storage.fillLevels[110] = 9000
        env.dayTime = 9 * 3600000
        StorageMonitor.refreshStorageMonitorData(m) frame()
        note = T("Flour: empty in 9.0 h")
        pp.storage.fillLevels[110] = 4500
        env.dayTime = 10 * 3600000
        StorageMonitor.refreshStorageMonitorData(m) frame()
        soon = TP("Flour: empty in")
    """)
    g = lua.globals()
    check(g.note is not None and lua.eval("isColor(note, C('warn'))"), "KIND-012 the input that runs out first, amber")
    check(g.soon is not None and lua.eval("isColor(soon, C('full'))"), "KIND-012 red under 6 h: %s" % (g.soon and g.soon.text))


def test_pen_panel():
    lua = rt(R.KINDS, """
        barn.getConditionInfos = function()
            return {{title = "Productivity", ratio = 0.8, valueText = "80 %"}, {title = "Water", ratio = 0.3},
                    {title = "Straw", ratio = 0.1}, {title = "Hidden", ratio = 0.5, disabled = true},
                    {title = "Liquid manure", ratio = 0.95, invertedBar = true}}
        end
        show("Cow Barn")
        spec = m.spec_storageMonitor
        animals = T("ANIMALS")
        count = T("24/40")
        conds = {}
        for i, c in ipairs(spec.snapshot.panel.conditions) do conds[i] = c.title end
        valueText = T("80 %")
        -- bar colors: food 60 % green, water 30 % amber, straw 10 % red, manure 95 % like a fill level (red)
        colors = {}
        for _, b in ipairs(barList()) do
            if b.v0 > 0.15 and b.v0 < 0.34 and not isColor(b, C("track")) then
                table.insert(colors, (isColor(b, C("ok")) and "ok") or (isColor(b, C("warn")) and "warn") or (isColor(b, C("full")) and "full") or "?")
            end
        end
        barn.getNumOfAnimals = function() return 40 end
        StorageMonitor.refreshStorageMonitorData(m) frame()
        full = T("40/40")
    """)
    g = lua.globals()
    check(g.animals is not None and lua.eval("isColor(count, C('ok'))") and lua.eval("isColor(full, C('warn'))"),
          "KIND-020 ANIMALS <n>/<places>, amber when full, else green")
    check(list(g.conds.values()) == ["Food", "Productivity", "Water", "Straw", "Liquid manure"],
          "KIND-021 Food first, then the game's conditions, disabled ones left out: %s" % list(g.conds.values()))
    check(g.valueText is not None, "KIND-021 the game's value text")
    check(list(g.colors.values()) == ["ok", "ok", "warn", "full", "full"],
          "KIND-021 bars red under 20 %%, amber under 50 %%, green above; a tank like a fill level: %s" % list(g.colors.values()))


def test_pen_food():
    lua = rt(R.KINDS, """
        local env = g_currentMission.environment
        env.dayTime, env.currentDay = 8 * 3600000, 3
        env.timeAdjustment = 2
        barn.spec_husbandryFood = {litersPerHour = 1000}
        show("Cow Barn")
        spec = m.spec_storageMonitor
        hours = spec.snapshot.panel.foodHours
        note = T("Food for 30 h")
        -- without the game's number: how fast the food fell
        barn.spec_husbandryFood = nil
        StorageMonitor.refreshStorageMonitorData(m)
        barn.getTotalFood = function() return 50000 end
        env.dayTime = 9 * 3600000
        StorageMonitor.refreshStorageMonitorData(m) frame()
        seen = spec.snapshot.panel.foodHours
        red = TP("Food for 5.0 h")
        barn.getTotalFood = function() return 49999.5 end
        env.dayTime = 10 * 3600000
        StorageMonitor.refreshStorageMonitorData(m)
        slow = spec.snapshot.panel.foodHours
    """)
    g = lua.globals()
    check(abs(g.hours - 30) < 1e-6 and g.note is not None and lua.eval("isColor(note, C('warn'))"),
          "KIND-022 the pen's liters per hour times the time scale: 60,000 l at 2,000 l/h = 30 h, amber")
    check(abs(g.seen - 5) < 1e-6 and g.red is not None and lua.eval("isColor(red, C('full'))"),
          "KIND-022 else how fast the food fell: 50,000 l at 10,000 l/h = 5 h, red (%s)" % g.seen)
    check(g.slow is not None, "KIND-022 a fall of more than 1 l per hour counts")
    lua2 = rt(R.KINDS, """
        barn.spec_husbandryFood = {litersPerHour = 100}
        show("Cow Barn")
        green = T("Food for 25.0 days")
    """)
    check(lua2.eval("isColor(green, C('ok'))"), "KIND-022 green from 48 h")


def test_bunker_panels():
    lua = rt(R.KINDS, """
        show("Bunker Silo")
        state = T("FERMENTING")
        pct = T("45%")
        level = T("IN THE SILO  250000 l")
        stateText = T("Fermenting")
        bunker.spec_bunkerSilo.bunkerSilo.state = 0
        StorageMonitor.refreshStorageMonitorData(m) frame()
        filling = T("FILLING")
        fillPct = T("80%")
        bunker.spec_bunkerSilo.bunkerSilo.state = 2
        StorageMonitor.refreshStorageMonitorData(m) frame()
        ready = T("100%")
        show("Bunker Row")
        rowLabel = T("Ready")
        cell1 = T("1  Ready")
        cell2 = T("2  Filling")
        count = T("1/2")
        noPercent = m.spec_storageMonitor.snapshot.noPercent
    """)
    g = lua.globals()
    check(g.state is not None and lua.eval("isColor(pct, C('warn'))") and g.level is not None and lua.eval("isColor(stateText, C('warn'))"),
          "KIND-031 one bunker: its state in capitals, its percent big, IN THE SILO, the state")
    check(g.filling is not None and lua.eval("isColor(fillPct, C('accent'))"), "KIND-030 filling: its compaction, accent")
    check(lua.eval("isColor(ready, C('ok'))"), "KIND-030 fermented: ready, 100 %, green")
    check(g.rowLabel is not None and g.cell1 is not None and g.cell2 is not None and lua.eval("isColor(count, C('ok'))"),
          "KIND-031 a row: <ready>/<count> and a cell per bunker")
    check(g.noPercent is True, "DISP-023 a bunker silo shows no percent")
    lua2 = rt(R.KINDS, """
        multi.spec_multiBunkerSilo.bunkerSilos[1].state = 1
        multi.spec_multiBunkerSilo.bunkerSilos[1].fermentingPercent = 0.301
        show("Bunker Row")
        none = T("0/2")
        up = T("31%")
    """)
    check(lua2.eval("isColor(none, C('warn'))") and lua2.eval("up") is not None, "KIND-030 KIND-031 fermenting rounded up, amber when none is ready")


def test_shed_panel():
    lua = rt(R.KINDS, """
        show("Bale Shed")
        cap = T("CAPACITY")
        pct = T("25%")
        stored = T("STORED  30 / 120")
        used = T("USED  120000 l")
        products = T("2 PRODUCTS")
    """)
    g = lua.globals()
    check(g.cap is not None and lua.eval("isColor(pct, C('ok'))") and g.stored is not None and g.used is not None and g.products is not None,
          "KIND-032 a shed: CAPACITY, its percent, STORED n / places, USED and <n> PRODUCTS")


def test_beehive_panel():
    lua = rt(R.KINDS2, """
        local p = {getName = function() return "Honey Market" end}
        local st = {owningPlaceable = p, isSellingPoint = true, acceptedFillTypes = {[150] = true}}
        function st:getEffectiveFillTypePrice(ft) return 2 end
        addFillType(150, "HONEY", "Honey")
        g_fillTypeManager.getFillTypeIndexByName = function(self, name) for i, f in pairs(fillTypes) do if f.name == name then return i end end end
        g_currentMission.storageSystem.getUnloadingStations = function() return {st} end
        show("Beehives")
        hives = T("2")
        honey = T("30 l")
        producing = T("Producing")
        flying = T("Flying")
        spotFull = T("Full")
        worth = T("$60")
        g_currentMission.beehiveSystem = {isProductionActive = false, isFxActive = false}
        spot.spec_beehivePalletSpawner.palletLimitReached = false
        StorageMonitor.refreshStorageMonitorData(m) frame()
        winter = T("Winter break")
        resting = T("Resting")
        ok = T("OK")
        spot.spec_beehivePalletSpawner = nil
        m:rescanStorageMonitor() StorageMonitor.refreshStorageMonitorData(m) frame()
        none = T("None")
        hint = T("Honey goes onto pallets at the pallet spot")
    """)
    g = lua.globals()
    check(g.hives is not None and g.honey is not None and lua.eval("isColor(producing, C('ok'))") and g.flying is not None
          and lua.eval("isColor(spotFull, C('full'))") and g.worth is not None,
          "KIND-040 hives, honey per day, Producing, Flying, a full pallet spot in red, the worth per day")
    check(lua.eval("isColor(winter, C('warn'))") and g.resting is not None and lua.eval("isColor(ok, C('ok'))") and lua.eval("isColor(none, C('full'))"),
          "KIND-040 Winter break, Resting, the spot OK or None")
    check(g.hint is not None, "KIND-041 an empty beehives list says where the honey goes")


def test_money_panel():
    lua = rt(R.KINDS2, """
        show("My farm's money")
        balance = T("$1,250,000")
        loan = T("$300,000")
        credit = T("$200,000")
        income = T("+$42,000")
        costs = T("-$151,200")
        net = T("-$109,200")
        heads = T("TODAY") ~= nil and T("AMOUNT") ~= nil
        title = T("New Vehicles Cost")
        farm.money = -5 farm.loan = 0 farm.loanMax = nil
        farm.stats.finances = {}
        StorageMonitor.refreshStorageMonitorData(m) frame()
        negative = T("-$5")
        noLoan = T("$0")
        noCredit = T("--")
        empty = T("No income or costs today yet")
        -- without the game's list of categories: the farm's own, by name
        FinanceStats = nil
        farm.stats.finances = {soldMilk = 10, other = 0.2}
        StorageMonitor.refreshStorageMonitorData(m) frame()
        milk = T("Sold Milk")
    """)
    g = lua.globals()
    check(lua.eval("isColor(balance, C('ok'))") and lua.eval("isColor(loan, C('warn'))") and g.credit is not None
          and lua.eval("isColor(income, C('ok'))") and lua.eval("isColor(costs, C('full'))") and lua.eval("isColor(net, C('full'))"),
          "KIND-050 balance, loan, credit left, income, costs and the net today")
    check(lua.eval("isColor(negative, C('full'))") and lua.eval("isColor(noLoan, C('ok'))") and g.noCredit is not None,
          "KIND-050 a negative balance red, no loan green, -- without a limit")
    check(g.heads and g.title is not None and g.empty is not None, "KIND-051 heads, the category's name split into words, and the empty text")
    check(g.milk is not None, "KIND-051 categories by name when the game has no list")


# ---------------------------------------------------------------------------------------------------------------
# ALERT
# ---------------------------------------------------------------------------------------------------------------

def test_alerts_of_kinds():
    full = rt("""
        m = newMonitor(false)
        sNear.fillLevels[100] = 1000000 sNear.fillLevels[101] = nil
        frame()
        fullText = alertTexts()
    """)
    check(full.eval("fullText") == "Full", "ALERT-001 Full at 100 %%: %s" % full.eval("fullText"))
    lua = rt(R.KINDS, """
        set(m, "alerts", 2)
        -- the bakery: cake (an output) full; bread missing-inputs with no empty input
        local pp = bakery.spec_productionPoint.productionPoint
        pp.storage.fillLevels[112] = 49000
        pp.storage.fillLevels[110] = 100
        show("Bakery")
        bakeryAlerts = alertKeys()
        bakeryTexts = alertTexts()
        -- flour empty: no Missing inputs on top of it
        pp.storage.fillLevels[110] = 0
        StorageMonitor.refreshStorageMonitorData(m)
        bakeryEmpty = alertKeys()
        -- the barn: milk full, straw low, manure full
        addFillType(160, "MILK", "Milk")
        barn.spec_husbandry.storage.fillLevels[160] = 99000
        barn.spec_husbandry.storage.capacities[160] = 100000
        barn.getConditionInfos = function() return {{title = "Water", ratio = 0.05}, {title = "Productivity", ratio = 0.01, valueText = "1 %"},
            {title = "Straw", ratio = 0.15}, {title = "Liquid manure", ratio = 0.96, invertedBar = true}} end
        show("Cow Barn")
        barnTexts = alertTexts()
        -- the shed at 100 of 120
        shed.spec_objectStorage.numStoredObjects = 110
        show("Bale Shed")
        shedTexts = alertTexts()
    """)
    g = lua.globals()
    check("itemFull_112" in g.bakeryAlerts and "Cake is full" in g.bakeryTexts and "missingInputs" in g.bakeryAlerts
          and "Missing inputs" in g.bakeryTexts, "ALERT-002 ALERT-003 an output full, a line missing inputs: %s" % g.bakeryTexts)
    check("empty_110" in g.bakeryEmpty and "missingInputs" not in g.bakeryEmpty, "ALERT-003 no Missing inputs when an input is empty: %s" % g.bakeryEmpty)
    check(g.barnTexts == "Milk is full|Low Water: 5%|Liquid manure is full",
          "ALERT-002 ALERT-004 a pen's milk full, water under 10 %% low, straw at 15 %% not, manure full; productivity no alert: %s" % g.barnTexts)
    check(g.shedTexts == "Nearly full: 92%", "ALERT-005 a shed nearly full by its bales: %s" % g.shedTexts)


def test_alerts_more():
    lua = rt(R.KINDS2, """
        set(m, "alerts", 2)
        spot.spec_beehivePalletSpawner = nil
        show("Beehives")
        hives = alertTexts()
        farm.money = -1
        show("My farm's money")
        money = alertTexts()
    """)
    check(lua.eval("hives") == "No honey pallet spot", "ALERT-005 beehives without a pallet spot")
    check(lua.eval("money") == "Account overdrawn", "ALERT-005 a negative balance")
    lua2 = rt(R.FARM, """
        set(m, "alerts", 2)
        local p = {getName = function() return "Grain Elevator" end}
        local st = {owningPlaceable = p, isSellingPoint = true, acceptedFillTypes = {[1] = true}}
        function st:getEffectiveFillTypePrice(ft) return 1 end
        g_currentMission.storageSystem.getUnloadingStations = function() return {st} end
        g_fillTypeManager.getFillTypeIndexByName = function(self, name) for i, f in pairs(fillTypes) do if f.name == name then return i end end end
        set(m, "priceAlert", {fill = "FT1", price = 1000})
        showScreen("fields")
        order = alertKeys()
    """)
    check(lua2.eval("order") == "ready_12,withered_3,harvestRain,price_FT1", "ALERT-006 ALERT-007 a board's problems first, then the price alert: %s" % lua2.eval("order"))


def test_alert_footer():
    lua = rt("""
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        frame()
        spec.alertList = {{key = "a", text = "First"}, {key = "b", text = "Second"}}
        StorageMonitor.refreshStorageMonitorData = function() end
        drawn = {}
        StorageMonitor.clock = 0 for _, l in ipairs(listeners) do l:draw() end
        one = TP("! First  (1/2)")
        stripeOn = #barsAt(0.107, 0.109, "full")
        drawn = {}
        StorageMonitor.clock = 3000 for _, l in ipairs(listeners) do l:draw() end
        two = TP("! Second  (2/2)")
        drawn = {}
        StorageMonitor.clock = 6700 for _, l in ipairs(listeners) do l:draw() end
        again = TP("! First")
        stripeOff = #barsAt(0.107, 0.109, "full")
        spec.alertList = {{key = "a", text = string.rep("long words ", 20)}}
        drawn = {}
        for _, l in ipairs(listeners) do l:draw() end
        local d = TP("! long")
        wide = getText3DWidth(0.030 * SCALE, d.text) / SCALE
        spec.layout = {pages = 2, perPage = 42, cols = 3, rows = 14, rowH = 0.03, size = 0.018}
        drawn = {}
        for _, l in ipairs(listeners) do l:draw() end
        local d2 = TP("! long")
        narrow = getText3DWidth(0.030 * SCALE, d2.text) / SCALE
        redText = isColor(d2, C("full"))
    """)
    g = lua.globals()
    check(g.one is not None and g.two is not None and g.again is not None, "ALERT-010 several alerts take turns every 3 s with (n/count)")
    check(g.stripeOn == 1 and g.stripeOff == 0, "ALERT-010 the red stripe blinks: on for 650 of every 1000 ms")
    check(g.wide <= 1.22 + 1e-9 and g.wide > 1.05 and g.narrow <= 1.05 + 1e-9 and g.redText,
          "ALERT-010 red, shortened to fit, less wide with pages (%.3f, %.3f)" % (g.wide, g.narrow))


def test_alert_repeat():
    lua = rt("""
        notes = {}
        FSBaseMission = {INGAME_NOTIFICATION_CRITICAL = 7}
        g_currentMission.addIngameNotification = function(self, kind, text) table.insert(notes, text) end
        m = newMonitor(false)
        set(m, "alerts", 3) m:rescanStorageMonitor()
        StorageMonitor.clock = 1000
        local function blink()
            sNear.fillLevels[100] = 10 StorageMonitor.refreshStorageMonitorData(m)
            sNear.fillLevels[100] = 950000 StorageMonitor.refreshStorageMonitorData(m)
            return #notes
        end
        StorageMonitor.refreshStorageMonitorData(m)
        first = blink()
        StorageMonitor.clock = 1000 + 599000 second = blink()
        StorageMonitor.clock = 1000 + 600000 third = blink()
    """)
    check((lua.eval("first"), lua.eval("second"), lua.eval("third")) == (1, 1, 2),
          "ALERT-022 the same alert again only after 10 minutes (%s %s %s)" % (lua.eval("first"), lua.eval("second"), lua.eval("third")))


def test_connected_through_unloading():
    lua = rt("""
        extra = makeStorage({[100] = 3000}, 10000, {}, 60, 0)
        local unloading = {rootNode = newNode(60, 0, 0), targetStorages = {[extra] = extra, [sNear] = sNear}}
        sNear.unloadingStations[unloading] = unloading
        m = newMonitor(false)
        set(m, "connected", true) m:rescanStorageMonitor() frame()
        title = m.spec_storageMonitor.target.title
    """)
    check(lua.eval("title") == "Multifruit Silo + 3 connected", "STORE-012 storages sharing an unloading station too: %s" % lua.eval("title"))


def test_alert_messages():
    lua = rt("""
        notes = {}
        FSBaseMission = {INGAME_NOTIFICATION_CRITICAL = 7}
        g_currentMission.addIngameNotification = function(self, kind, text) table.insert(notes, text) end
        local p = {getName = function() return "Grain Elevator" end}
        local st = {owningPlaceable = p, isSellingPoint = true, acceptedFillTypes = {[100] = true}}
        function st:getEffectiveFillTypePrice(ft) return 0.5 end
        g_currentMission.storageSystem.getUnloadingStations = function() return {st} end
        g_fillTypeManager.getFillTypeIndexByName = function(self, name) for i, f in pairs(fillTypes) do if f.name == name then return i end end end
        a = newMonitor(false) b = newMonitor(false)
        for _, x in ipairs({a, b}) do set(x, "alerts", 3) x:rescanStorageMonitor() StorageMonitor.refreshStorageMonitorData(x) end
        for _, x in ipairs({a, b}) do set(x, "priceAlert", {fill = "WHEAT", price = 400}) StorageMonitor.refreshStorageMonitorData(x) end
        -- two monitors at the same silo: one message for a new alert
        sNear.fillLevels[100] = 950000
        StorageMonitor.refreshStorageMonitorData(a) StorageMonitor.refreshStorageMonitorData(b)
        -- on screen only: no messages
        c = newMonitor(false) set(c, "alerts", 2) c:rescanStorageMonitor()
        sNear.fillLevels[100] = 10 StorageMonitor.refreshStorageMonitorData(c)
        sNear.fillLevels[100] = 990000 StorageMonitor.announced = {} StorageMonitor.refreshStorageMonitorData(c)
    """)
    notes = list(lua.eval("notes").values())
    check(notes.count("Wheat sells for $500 at Grain Elevator") == 1, "ALERT-022 a price alert once for all monitors: %s" % notes)
    check(notes.count("Multifruit Silo: Nearly full: 95%") == 1, "ALERT-020 ALERT-022 one message from two monitors: %s" % notes)
    check(len(notes) == 2, "ALERT-020 On the screen only gives no message: %s" % notes)


# ---------------------------------------------------------------------------------------------------------------
# HIST: rates and the graph
# ---------------------------------------------------------------------------------------------------------------

def test_rate_samples():
    lua = rt("""
        h = {}
        local function snap(level) return {items = {{fillType = 100, level = level}}, used = level} end
        local s = snap(0)
        StorageMonitor.updateRates(h, s, 10, "k", 100)
        s = snap(10) StorageMonitor.updateRates(h, s, 10 + 4 / 60, "k", 90)
        fourMin = #h.samples
        s = snap(25) StorageMonitor.updateRates(h, s, 10.25, "k", 75)
        quarter = s.rate
        item = s.items[1].rate
        food = s.foodRate
        for t = 10.25, 13, 5 / 60 do s = snap(t) StorageMonitor.updateRates(h, s, t, "k") end
        span = h.samples[#h.samples].t - h.samples[1].t
        -- back in time, a jump, another key: start again
        s = snap(1) StorageMonitor.updateRates(h, s, 12, "k") back = #h.samples
        s = snap(1) StorageMonitor.updateRates(h, s, 12.5, "k") s = snap(1) StorageMonitor.updateRates(h, s, 14.6, "k") jump = #h.samples
        s = snap(1) StorageMonitor.updateRates(h, s, 14.7, "other") other = #h.samples
        left1 = StorageMonitor.hoursLeft(100, 1000, -50)
        left2, toward2 = StorageMonitor.hoursLeft(100, 1000, 300)
        left3 = StorageMonitor.hoursLeft(100, nil, 300)
        left4 = StorageMonitor.hoursLeft(100, 1000, 0.9)
        d = StorageMonitor.formatDuration(0.001) .. "|" .. StorageMonitor.formatDuration(12.4) .. "|" .. StorageMonitor.formatDuration(47.6)
    """)
    g = lua.globals()
    check(g.fourMin == 1, "HIST-001 a sample every 5 in-game minutes (%d)" % g.fourMin)
    check(abs(g.quarter - 100) < 1e-6 and abs(g.item - 100) < 1e-6 and abs(g.food + 100) < 1e-6,
          "HIST-001 the rate of the storage, a product and the food after a quarter hour (%s, %s, %s)" % (g.quarter, g.item, g.food))
    check(g.span <= 2 + 1e-6 and g.span > 1.9, "HIST-001 samples kept for 2 in-game hours (%.3f)" % g.span)
    check(g.back == 1 and g.jump == 1 and g.other == 1, "HIST-002 back in time, a jump over 2 h, another screen: start again")
    check(g.left1 == 2 and g.left2 == 3 and g.toward2 == "full" and g.left3 is None and g.left4 is None,
          "HIST-003 time left to empty, to full, none without a capacity or under 1 l/h")
    check(g.d == "1 min|12 h|48 h" or g.d == "1 min|12 h|2.0 days", "HIST-004 durations: %s" % g.d)
    check(lua.eval("StorageMonitor.formatDuration(47.4)") == "47 h" and lua.eval("StorageMonitor.formatDuration(48)") == "2.0 days",
          "HIST-004 <n> h under 48 hours, days from 48")
    check(lua.eval("StorageMonitor.formatDuration(9.94)") == "9.9 h" and lua.eval("StorageMonitor.formatDuration(10.4)") == "10 h",
          "HIST-004 <n.n> h under 10 hours, whole hours from 10")


def test_rate_in_list():
    lua = rt("""
        local env = g_currentMission.environment
        env.dayTime, env.currentDay = 8 * 3600000, 3
        m = newMonitor(false)
        frame()
        sNear.fillLevels[101] = 5021
        sNear.fillLevels[100] = 50000
        env.dayTime = 9 * 3600000
        StorageMonitor.refreshStorageMonitorData(m) frame()
        up = T("+5.0k/h")
        down = T("-50k/h")
        local track = nil
        for _, b in ipairs(barList()) do if isColor(b, C("track")) and b.v0 > 0.45 then track = b end end
        right = track.u1
    """)
    g = lua.globals()
    check(lua.eval("isColor(up, C('ok'))") and lua.eval("isColor(down, C('warn'))"), "HIST-005 the rate in the row: green rising, amber falling")
    check(abs(g.right - 1.050) < 1e-6, "HIST-005 the bars end shorter for it (%s)" % g.right)


def test_history_per_screen():
    lua = rt("""
        local env = g_currentMission.environment
        env.dayTime, env.currentDay = 8 * 3600000, 3
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        frame()
        set(m, "pick", {30, 0}) m:rescanStorageMonitor() StorageMonitor.refreshStorageMonitorData(m)
        env.dayTime = 9 * 3600000
        sNear.fillLevels[100] = sNear.fillLevels[100] + 10000
        set(m, "pick", {4, 0}) m:rescanStorageMonitor() StorageMonitor.refreshStorageMonitorData(m)
        back = spec.snapshot.rate
        weak = getmetatable(spec.histories).__mode
    """)
    check(abs(lua.eval("back") - 10000) < 1e-6, "HIST-006 coming back to a screen keeps its rates")
    check(lua.eval("weak") == "k", "HIST-006 a screen whose building is gone drops out (weak keys)")


def test_graph():
    lua = rt("""
        h = {}
        StorageMonitor.updateGraph(h, 10, 1, 100)
        StorageMonitor.updateGraph(h, 10.4, 2, 100) a = #h.graph
        StorageMonitor.updateGraph(h, 10.5, 3, 100) b = #h.graph
        for t = 11, 40, 0.5 do StorageMonitor.updateGraph(h, t, t, 100) end
        span = h.graph[#h.graph].t - h.graph[1].t
        StorageMonitor.updateGraph(h, 39, 1, 100) back = #h.graph
        StorageMonitor.updateGraph(h, 70, 1, 100) jump = #h.graph
    """)
    g = lua.globals()
    check(g.a == 1 and g.b == 2 and g.span <= 24 + 1e-6 and g.back == 1 and g.jump == 1,
          "HIST-010 a sample per half hour for 24 hours; it starts again when time goes back or jumps (%s %s %.2f %s %s)"
          % (g.a, g.b, g.span, g.back, g.jump))
    lua = rt("""
        local env = g_currentMission.environment
        env.dayTime, env.currentDay = 6 * 3600000, 2
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        set(m, "mode", 3) frame()
        filling = T("The graph fills over the next in-game day")
        heads = T("LAST 24 IN-GAME HOURS") ~= nil and T("NOW 10%") ~= nil and T("now") ~= nil and T("-12 h") ~= nil and T("-24 h") ~= nil
        cols = #barsAt(0.467, 0.469)
        empties = #barsAt(0.467, 0.469, "stackFree")
        green = #barsAt(0.46, 0.85, "ok")
        env.dayTime = env.dayTime + 1800000
        StorageMonitor.refreshStorageMonitorData(m) frame()
        filled = T("The graph fills over the next in-game day") == nil
    """)
    g = lua.globals()
    check(g.filling is not None and g.filled, "HIST-013 until there are two samples: The graph fills over the next in-game day")
    check(g.heads, "HIST-011 LAST 24 IN-GAME HOURS, NOW <value>, now, -12 h, -24 h")
    check(g.cols == 48 and g.empties == 47 and g.green >= 1, "HIST-011 HIST-012 48 columns, empty ones without a sample, the newest in the level's color (%d, %d)" % (g.cols, g.empties))
    lua = rt("""
        h = {graph = {}}
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        local env = g_currentMission.environment
        env.dayTime, env.currentDay = 6 * 3600000, 2
        frame()
        spec.snapshot = {items = {}, used = 0, capacity = 0, count = 0, showGraph = true,
            graph = {{t = 2 * 24 + 5, v = 300}, {t = 2 * 24 + 5.5, v = -100}}, graphNow = {v = 1000}}
        spec.layout = StorageMonitor.computeListLayout(0)
        StorageMonitor.refreshStorageMonitorData = function() end
        drawn = {}
        for _, l in ipairs(listeners) do l:draw() end
        nowText = T("NOW 1000 l")
        top = T("1.1k")
        bottom = T("-100")
        accent = #barsAt(0.46, 0.9, "accent")
    """)
    g = lua.globals()
    check(g.nowText is not None and g.top is not None and g.bottom is not None and g.accent == 3,
          "HIST-012 without a capacity the amount in the accent color from the lowest to 8 %% above the highest")


def test_shed_and_money_graph():
    lua = rt(R.KINDS, """
        local env = g_currentMission.environment
        env.dayTime, env.currentDay = 6 * 3600000, 2
        show("Bale Shed")
        set(m, "mode", 3) StorageMonitor.refreshStorageMonitorData(m)
        shedSample = m.spec_storageMonitor.snapshot.graph[1]
        show("Bunker Silo")
    """)
    s = lua.eval("shedSample")
    check(s.v == 30 and s.cap == 120, "HIST-010 a shed's graph is its bales of its places (%s / %s)" % (s.v, s.cap))
    lua = rt(R.KINDS2, """
        local env = g_currentMission.environment
        env.dayTime, env.currentDay = 6 * 3600000, 2
        set(m, "mode", 3)
        show("My farm's money")
        spec = m.spec_storageMonitor
        graphShown = spec.snapshot.showGraph and spec.snapshot.finance
        sample = spec.snapshot.graph[1].v
        nowMoney = T("NOW $1,250,000")
        green = #barsAt(0.46, 0.85, "ok")
        farm.money = -1000000
        env.dayTime = env.dayTime + 1800000
        StorageMonitor.refreshStorageMonitorData(m) frame()
        red = #barsAt(0.46, 0.85, "full")
        noFinanceList = T("TODAY") == nil
    """)
    g = lua.globals()
    check(g.graphShown and g.sample == 1250000 and g.nowMoney is not None, "HIST-020 the money screen's history is the balance, NOW <money>")
    check(g.green >= 1 and g.red >= 1, "HIST-020 green above 0, red below")
    check(g.noFinanceList, "HIST-021 in history mode the balance's graph in place of the day's finances")
    lua = rt(R.FARM, """
        set(m, "mode", 3)
        showScreen("fields")
        noGraph = spec.snapshot.graph == nil and not spec.snapshot.showGraph
    """)
    check(lua.eval("noGraph"), "HIST-014 FARM-010 boards have no graph")


def test_server_history():
    lua = rt(R.FARM, """
        sent = {}
        g_server = {broadcastEvent = function(self, event) table.insert(sent, event) end}
        local env = g_currentMission.environment
        env.dayTime, env.currentDay = 10 * 3600000, 5
        reads = 0
        local realCollect = StorageMonitor.collectStorageCandidates
        StorageMonitor.collectStorageCandidates = function(...) reads = reads + 1 return realCollect(...) end
        StorageMonitor.updateServer(14000) early = #sent
        StorageMonitor.updateServer(1000) first = #sent
        key = spec.serverHistory.key
        -- the nearest: the multifruit silo at (4, 0)
        for i = 1, 7 do StorageMonitor.updateServer(15000) end     -- 105 s: no new look yet
        looks = reads
        StorageMonitor.updateServer(15000)                       -- 120 s
        looks2 = reads
        set(m, "pick", {30, 0})
        env.dayTime = env.dayTime + 1800000
        StorageMonitor.updateServer(15000)
        looks3 = reads
        key2 = spec.serverHistory.key
        resetSent = sent[#sent].reset
        -- a board: no history
        local before = #sent
        for _, c in ipairs(StorageMonitor.collectStorageCandidates(m)) do if c.kind == "fields" then set(m, "pick", {c.anchor[1], c.anchor[2]}) end end
        env.dayTime = env.dayTime + 1800000
        StorageMonitor.updateServer(15000)
        boardSent = #sent - before
        -- saved: the spot and the samples
        saved = {}
        set(m, "pick", {30, 0})
        local xml = {setValue = function(self, k, v) saved[k] = v end}
        StorageMonitor.saveToXMLFile(m, xml, "k")
        g_server = nil
    """)
    g = lua.globals()
    check(g.early == 0 and g.first == 1, "HIST-030 the server reads every 15 seconds")
    check(g.key == "4.0,0.0", "HIST-030 HIST-032 the nearest without a pick; its spot with one decimal: %s" % g.key)
    check(g.looks == 1 and g.looks2 == 2 and g.looks3 == 3, "HIST-030 a new look every 2 minutes and when the pick changes (%s %s %s)"
          % (g.looks, g.looks2, g.looks3))
    check(g.key2 == "30.0,0.0" and g.resetSent is True, "HIST-031 another screen starts the history again on every game")
    check(g.boardSent == 0, "HIST-030 boards keep no history")
    check(g.saved["k.history#key"] == "30.0,0.0" and g.saved["k.history.s(0)#t"] is not None and g.saved["k.history.s(0)#v"] is not None
          and g.saved["k.history.s(0)#c"] == 1000000, "HIST-032 the history is saved with its spot, time, value and capacity")
    lua = rt("""
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        set(m, "mode", 3)
        local env = g_currentMission.environment
        env.dayTime, env.currentDay = 10 * 3600000, 5
        spec.serverHistory = {key = "30.0,0.0", graph = {{t = 1, v = 1}, {t = 2, v = 2}}}
        frame()
        own = spec.snapshot.graph ~= spec.serverHistory.graph
        logs = {}
        g_server = {broadcastEvent = function() end}
        StorageMonitor.serverSampleNow = function() error("boom") end
        ok1 = pcall(StorageMonitor.updateServer, 15000)
        ok2 = pcall(StorageMonitor.updateServer, 15000)
        ok3 = pcall(StorageMonitor.updateServer, 15000)
        failed = spec.serverFailed
        local n = 0
        for _, l in ipairs(logs) do if string.find(l, "no history kept for a monitor after the error above", 1, true) then n = n + 1 end end
        logged = n
    """)
    g = lua.globals()
    check(g.own, "HIST-033 the server's history of another screen is not shown: the monitor's own")
    check(not g.ok1 and g.ok2 and g.ok3 and g.failed and g.logged == 1, "HIST-034 after an error on the server no history for that monitor, logged once")


# ---------------------------------------------------------------------------------------------------------------
# SET: the menu
# ---------------------------------------------------------------------------------------------------------------

def menu(lua, monitor="m"):
    lua.execute("StorageMonitor.openSettings(%s) StorageMonitor.openPendingDialog() lastMenu = dialogs[#dialogs]" % monitor)
    return list(lua.eval("lastMenu.options").values())


def test_menu_entries():
    lua = rt("""
        TextInputDialog = {show = function(cb, target, default, prompt, ime, maxChars, ok) table.insert(dialogs, {text = true, cb = cb, default = default, maxChars = maxChars, prompt = prompt}) end}
        m = newMonitor("silo")
        spec = m.spec_storageMonitor
        frame()
    """)
    opts = menu(lua)
    check(opts == ["Pick the storage (now: Multifruit Silo)", "Also show the silos connected to it", "Screen size (now: 2.4 m wide)",
                   "Height (now: 2.0 m above the ground)", "Brightness (now: Normal)", "Colors (now: Night blue)",
                   "Title: type your own", "Screen shows (now: Storage)", "Products shown (now: all)", "Alerts (now: On the screen)",
                   "Nearly full from (now: 90%)", "Price alert (now: Off)", "Slideshow (now: Off)"],
          "SET-001 SET-020 SET-021 SET-030 SET-040 SET-041 the menu and the defaults of a new monitor: %s" % opts)
    check(lua.eval("lastMenu.title") == "Better Digital Display" and lua.eval("lastMenu.text") == "Showing: Multifruit Silo",
          "SET-001 the menu's title and text")
    # connected toggles; title and the others
    lua.execute("lastMenu.callback(2) StorageMonitor.openPendingDialog()")
    check(lua.eval("spec.connected") is True and lua.eval("spec.target.title") == "Multifruit Silo + 2 connected", "SET-012 the connected entry switches it on")
    opts = menu(lua)
    check(opts[1] == "Show only this silo", "SET-012 while on it says Show only this silo")
    lua.execute("""
        lastMenu.callback(7) StorageMonitor.openPendingDialog()
        titleDialog = dialogs[#dialogs]
        titleDialog.cb(nil, "   My Silo   ", true)
    """)
    check(lua.eval("titleDialog.maxChars") == 40 and lua.eval("spec.title") == "My Silo", "SET-022 the title: 40 characters, spaces dropped")
    opts = menu(lua)
    check(opts[6] == "Title (now: My Silo)", "SET-001 the title entry shows it: %s" % opts[6])
    lua.execute("""
        lastMenu.callback(7) StorageMonitor.openPendingDialog()
        dialogs[#dialogs].cb(nil, "  ", true)
        frame()
    """)
    check(lua.eval("spec.title") == "" and lua.eval("T('MULTIFRUIT SILO + 2 CONNECTED')") is not None, "SET-022 an empty title shows the entry's name")
    lua.execute("dialogs[#dialogs].cb(nil, 'Ignored', false)")
    check(lua.eval("spec.title") == "", "SET-022 a canceled dialog changes nothing")
    # a monitor without a mount: no size entry
    lua.execute("m2 = newMonitor(false) frame()")
    opts = menu(lua, "m2")
    check(not any(o.startswith("Screen size") for o in opts) and not any(o.startswith("Height") for o in opts),
          "MOUNT-002 a model without a mount node has no size entry")
    check(abs(lua.eval("m2.spec_storageMonitor.mountWidth") - 2.4) < 1e-9 and abs(lua.eval("spec.mountWidth") - 2.4) < 1e-9,
          "MOUNT-002 a new monitor has the size it is bought at")


def test_menu_boards_and_message():
    lua = rt(R.FARM, """
        TextInputDialog = {show = function(cb, target, default, prompt, ime, maxChars, ok) table.insert(dialogs, {text = true, cb = cb, default = default, maxChars = maxChars, prompt = prompt}) end}
        showScreen("message")
    """)
    opts = menu(lua)
    check(opts[0] == "Write the message" and not any(o.startswith("Products shown") for o in opts),
          "SET-001 FARM-030 on the message board Write the message comes first, no products entry: %s" % opts[:2])
    lua.execute("""
        local env = g_currentMission.environment
        env.dayTime, env.currentDay = 14.5 * 3600000, 12
        lastMenu.callback(1) StorageMonitor.openPendingDialog()
        msgDialog = dialogs[#dialogs]
        msgDialog.cb(nil, "  Hello  ", true)
    """)
    check(lua.eval("msgDialog.maxChars") == 240 and lua.eval("spec.message") == "Hello" and abs(lua.eval("spec.messageTime") - (12 * 24 + 14.5)) < 1e-6,
          "FARM-030 the message: 240 characters, spaces dropped, its in-game time kept")
    lua.execute("""
        StorageMonitor.openMessage(m) StorageMonitor.openPendingDialog()
        dialogs[#dialogs].cb(nil, "", true)
    """)
    check(lua.eval("spec.message") == "" and lua.eval("spec.messageTime") == 0, "FARM-030 an empty text clears the message")
    lua.execute('showScreen("fields")')
    opts = menu(lua)
    check(not any(o.startswith("Products shown") for o in opts), "SET-001 no products entry on a board")
    lua.execute('showScreen("farm")')
    opts = menu(lua)
    check(any(o.startswith("Products shown") for o in opts), "SET-001 the products entry on all silos of the farm")


def test_menu_marks_and_dialogs():
    lua = rt("""
        m = newMonitor("silo")
        spec = m.spec_storageMonitor
        frame()
        visible = true
        g_gui.getIsDialogVisible = function() return visible end
        StorageMonitor.openBrightness(m)
        StorageMonitor.openPendingDialog() opened1 = #dialogs
        visible = false
        frame() opened2 = #dialogs
        brightness = dialogs[#dialogs].options
        StorageMonitor.openTheme(m) StorageMonitor.openPendingDialog() themes = dialogs[#dialogs].options
        StorageMonitor.openMode(m) StorageMonitor.openPendingDialog() modes = dialogs[#dialogs].options
        StorageMonitor.openAlerts(m) StorageMonitor.openPendingDialog() alerts = dialogs[#dialogs].options
        StorageMonitor.openFullAt(m) StorageMonitor.openPendingDialog() fullAt = dialogs[#dialogs].options
        dialogs[#dialogs].callback(1)
        chosen = spec.fullAt
        -- opening the menu looks for the storages first
        scans = 0
        local real = StorageMonitor.rescanStorageMonitor
        m.rescanStorageMonitor = function(...) scans = scans + 1 return real(...) end
        StorageMonitor.openSettings(m)
        m.rescanStorageMonitor = real
    """)
    g = lua.globals()
    check(g.opened1 == 0 and g.opened2 == 1, "SET-003 a dialog opens on a frame when no other dialog is visible")
    check(list(g.brightness.values()) == ["Very dim", "Dim", "Normal  <", "Bright", "Very bright"], "SET-002 SET-020 the current choice is marked")
    check(list(g.themes.values()) == ["Night blue  <", "Green", "Amber terminal", "Daylight"], "SET-021 the colors offered")
    check(list(g.modes.values()) == ["Storage  <", "Prices", "History (24 h)"], "SET-030 Screen shows offers Storage, Prices, History")
    check(list(g.alerts.values()) == ["Off", "On the screen  <", "On the screen and as a message"], "SET-040 the alert levels")
    check(list(g.fullAt.values()) == ["70%", "75%", "80%", "85%", "90%  <", "95%", "100%"] and g.chosen == 70, "SET-041 nearly full from 70 to 100 %")
    check(g.scans == 1, "SET-002 opening the menu looks for the storages nearby first")


def test_pick_list():
    lua = rt("""
        for i = 1, 25 do
            local p = placeable(string.format("Silo %02d", i), i, 1)
            p.spec_silo = {storages = {makeStorage({[100] = 5}, 1000, {}, i, 1)}}
            table.insert(g_currentMission.placeableSystem.placeables, p)
        end
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        m:rescanStorageMonitor()
        StorageMonitor.openPick(m) StorageMonitor.openPendingDialog()
        opts = dialogs[#dialogs].options
        text1 = dialogs[#dialogs].text
        set(m, "slides", {{4, 0}}) set(m, "slideTime", 2)
        StorageMonitor.openPick(m) StorageMonitor.openPendingDialog()
        text2 = dialogs[#dialogs].text
    """)
    opts = list(lua.eval("opts").values())
    nearby = [o for o in opts[1:] if o.endswith(" m)")]
    check(opts[0] == "Always the nearest  <" and len(nearby) == 20 and opts[1] == "Silo 01  (1 m)",
          "SET-010 Always the nearest, then up to 20 entries nearby with their distance: %s" % opts[:3])
    check(opts[21:] == ["All silos of my farm", "All my productions", "What my productions need", "When to sell", "Production profit", "Message board"],
          "SET-010 then every farm screen by name: %s" % opts[21:])
    check("slideshow is on" in lua.eval("text2") and "slideshow" not in lua.eval("text1"), "SET-010 the text says when a slideshow runs")


def test_products_shown():
    lua = rt("""
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        frame()
        for i = 1, 25 do sNear.fillLevels[i] = 1000 + i end
        StorageMonitor.refreshStorageMonitorData(m)
        StorageMonitor.openOnly(m) StorageMonitor.openPendingDialog()
        first = dialogs[#dialogs]
        opts1 = first.options
        for i = 2, 11 do
            StorageMonitor.openPendingDialog()
            local d = dialogs[#dialogs]
            d.callback(i)
            StorageMonitor.openPendingDialog()
        end
        ticked = #spec.only
        label = StorageMonitor.onlyLabel(spec)
        opts2 = dialogs[#dialogs].options
        reopened = #dialogs
        -- unticking
        dialogs[#dialogs].callback(2) StorageMonitor.openPendingDialog()
        afterUntick = #spec.only
        -- Done closes
        local n = #dialogs
        dialogs[#dialogs].callback(#dialogs[#dialogs].options)
        StorageMonitor.openPendingDialog()
        closed = #dialogs == n
        countShown = spec.snapshot.count
        capacityAll = spec.snapshot.capacity
        -- All products clears
        StorageMonitor.openOnly(m) StorageMonitor.openPendingDialog()
        dialogs[#dialogs].callback(1)
        cleared = #spec.only
        allLabel = StorageMonitor.onlyLabel(spec)
        g_fillTypeManager.getFillTypeIndexByName = function(self, name) for i, f in pairs(fillTypes) do if f.name == name then return i end end end
        set(m, "only", {"WHEAT"})
        oneLabel = StorageMonitor.onlyLabel(spec)
    """)
    g = lua.globals()
    o1 = list(g.opts1.values())
    check(o1[0] == "All products  <" and len(o1) == 22 and o1[-1] == "Done" and o1[1].startswith("[  ]  "),
          "SET-031 All products, up to 20 products unticked, Done: %s" % o1[:3])
    check(g.ticked == 8 and list(g.opts2.values()).count("Done") == 1 and sum(1 for x in g.opts2.values() if x.startswith("[x]")) == 8,
          "SET-031 at most 8 ticked, the list opens again (%d)" % g.ticked)
    check(g.afterUntick == 7 and g.closed, "SET-031 choosing a ticked one unticks it; Done closes")
    check(g.countShown == 7 and g.capacityAll == 1000000, "SET-032 only the ticked products are listed; the top panel counts the whole storage")
    check(g.cleared == 0 and g.allLabel == "all" and g.oneLabel == "Wheat" and g.label == "8 products",
          "SET-033 All products clears; the menu says all, the product, or <n> products")


def test_single_on_price_board():
    lua = rt("""
        local p = {getName = function() return "Grain Elevator" end}
        local st = {owningPlaceable = p, isSellingPoint = true, acceptedFillTypes = {[100] = true}}
        function st:getEffectiveFillTypePrice(ft) return 0.5 end
        g_currentMission.storageSystem.getUnloadingStations = function() return {st} end
        m = newMonitor(false)
        set(m, "only", {"WHEAT"}) set(m, "mode", 2) m:rescanStorageMonitor() frame()
        listed = T("BEST PRICE AT") ~= nil and T("WHEAT") == nil
    """)
    check(lua.eval("listed"), "SET-034 on the price board one ticked product is listed, not shown big")


def test_price_alert_menu():
    lua = rt("""
        local p = {getName = function() return "Grain Elevator" end}
        local st = {owningPlaceable = p, isSellingPoint = true, acceptedFillTypes = {[100] = true}}
        function st:getEffectiveFillTypePrice(ft) return 0.42 end
        g_currentMission.storageSystem.getUnloadingStations = function() return {st} end
        g_fillTypeManager.getFillTypeIndexByName = function(self, name) for i, f in pairs(fillTypes) do if f.name == name then return i end end end
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        frame()
        StorageMonitor.openPriceAlert(m) StorageMonitor.openPendingDialog()
        products = dialogs[#dialogs].options
        dialogs[#dialogs].callback(2) StorageMonitor.openPendingDialog()
        steps = dialogs[#dialogs].options
        stepText = dialogs[#dialogs].text
        dialogs[#dialogs].callback(6)
        alert = spec.priceAlert
        label = StorageMonitor.priceAlertLabel(spec.priceAlert)
        -- a screen without products: the farm's silos
        sNear.fillLevels = {}
        StorageMonitor.refreshStorageMonitorData(m)
        StorageMonitor.openPriceAlert(m) StorageMonitor.openPendingDialog()
        farmProducts = dialogs[#dialogs].options
        -- nothing sells: its text
        g_currentMission.storageSystem.getUnloadingStations = function() return {} end
        StorageMonitor.priceCache = nil
        StorageMonitor.openPriceAlert(m) StorageMonitor.openPendingDialog()
        noneText = dialogs[#dialogs].text
        -- Off
        dialogs[#dialogs].callback(1)
        off = spec.priceAlert == nil
    """)
    g = lua.globals()
    p = list(g.products.values())
    check(p == ["Off  <", "Wheat (now $420 at Grain Elevator)"], "SET-042 Off, then the products that sell: %s" % p)
    s = list(g.steps.values())
    check(s == ["From $441 (+5%)", "From $462 (+10%)", "From $483 (+15%)", "From $504 (+20%)", "From $546 (+30%)", "From $630 (+50%)"],
          "SET-043 prices 5 to 50 %% above today's best: %s" % s)
    check(g.alert.fill == "WHEAT" and g.alert.price == 630 and g.label == "Wheat from $630", "SET-043 the alert is the product and price")
    check(list(g.farmProducts.values())[1].startswith("Wheat"), "SET-042 a screen without products offers the farm's silos' products")
    check(g.noneText == "Nothing here sells anywhere. Pick a storage with products first." and g.off, "SET-042 nothing sells: its text; Off clears it")


def test_slideshow_menu():
    lua = rt("""
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        frame()
        StorageMonitor.openSlideshow(m) StorageMonitor.openPendingDialog()
        opts1 = dialogs[#dialogs].options
        dialogs[#dialogs].callback(2) StorageMonitor.openPendingDialog()
        timeOn = spec.slideTime
        opts2 = dialogs[#dialogs].options
        for i = 3, 12 do StorageMonitor.openPendingDialog() dialogs[#dialogs].callback(i) StorageMonitor.openPendingDialog() end
        count = #spec.slides
        label = StorageMonitor.slideshowLabel(spec)
        dialogs[#dialogs].callback(1) StorageMonitor.openPendingDialog()
        times = dialogs[#dialogs].options
        dialogs[#dialogs].callback(5)
        time5 = spec.slideTime
        -- a changed screen list starts the slideshow again at its first screen
        spec.slideIndex = 2
        local s = m:getStorageMonitorSettings() m:setStorageMonitorSettings(s) same = spec.slideIndex
        s = m:getStorageMonitorSettings() table.remove(s.slides, 1) m:setStorageMonitorSettings(s) restarted = spec.slideIndex
        -- one screen: it shows that one
        set(m, "slides", {{30, 0}}) set(m, "slideTime", 2) m:rescanStorageMonitor()
        one = spec.target.name
    """)
    g = lua.globals()
    o1 = list(g.opts1.values())
    check(o1[0] == "Time per screen (now: off)" and o1[1].startswith("[  ]  Multifruit Silo") and o1[-1] == "Done",
          "SET-050 the time, every entry of the pick list, Done: %s" % o1[:2])
    check(g.timeOn == 3 and list(g.opts2.values())[0] == "Time per screen (now: 20 s)", "SET-050 ticking a screen while off sets 20 s")
    check(g.count == 8 and g.label == "8 screens, 20 s each", "SET-050 at most 8 screens: %s" % g.label)
    check(list(g.times.values()) == ["Off: show the picked storage", "10 s", "20 s  <", "30 s", "60 s"] and g.time5 == 5,
          "SET-051 the times offered")
    check(g.same == 2 and g.restarted == 1, "SET-052 it starts again at its first screen when its screens change")
    check(g.one == "Grain Silo", "SET-052 with one screen it shows that one")


def test_values_clamped():
    lua = rt("""
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        local s = m:getStorageMonitorSettings()
        s.brightness, s.theme, s.mode, s.alerts, s.fullAt, s.slideTime = 99, 99, 99, 99, 120, 99
        s.slides = {} for i = 1, 12 do table.insert(s.slides, {i, i}) end
        s.only = {} for i = 1, 12 do table.insert(s.only, "P" .. i) end
        table.insert(s.only, 1, "")
        s.title = string.rep("x", 300) s.message = string.rep("y", 2000)
        s.priceAlert = {fill = "WHEAT", price = 0}
        m:setStorageMonitorSettings(s)
        hi = {spec.brightness, spec.theme, spec.mode, spec.alerts, spec.fullAt, spec.slideTime, #spec.slides, #spec.only, #spec.title, #spec.message}
        noPrice = spec.priceAlert == nil
        s.brightness, s.theme, s.mode, s.alerts, s.fullAt, s.slideTime = -5, -5, -5, -5, 10, -5
        m:setStorageMonitorSettings(s)
        lo = {spec.brightness, spec.theme, spec.mode, spec.alerts, spec.fullAt, spec.slideTime}
        utf8Strlen = function(s) return #s end
        utf8Substr = function(s, i, n) return string.sub(s, i + 1, i + n) end
        m:setStorageMonitorSettings(s)
        utfTitle, utfMessage = #spec.title, #spec.message
        -- a change goes back to page 1, measures the title again and looks for the entry
        spec.page, spec.headerTitle, spec.scanTimer = 3, "X", 0
        m:setStorageMonitorSettings(m:getStorageMonitorSettings())
        reset = spec.page == 1 and spec.headerTitle == nil and spec.scanTimer == math.huge
    """)
    hi = list(lua.eval("hi").values())
    check(hi[:6] == [5, 4, 3, 3, 100, 5] and hi[6] == 8 and hi[7] == 8, "SET-060 values kept in range (high): %s" % hi)
    check(hi[8] <= 160 and hi[9] <= 960 and lua.eval("utfTitle") == 40 and lua.eval("utfMessage") == 240,
          "SET-060 the title 40 characters, the message 240: %s" % [hi[8], hi[9], lua.eval("utfTitle"), lua.eval("utfMessage")])
    check(list(lua.eval("lo").values()) == [1, 1, 1, 1, 50, 1], "SET-060 values kept in range (low): %s" % list(lua.eval("lo").values()))
    check(lua.eval("noPrice"), "SET-060 a price alert needs a price above 0")
    check(lua.eval("reset"), "SET-061 a change goes back to page 1, measures the title and looks again")


def test_saving():
    lua = rt("""
        g = newMonitor("ground")
        saved = {}
        local xml = {setValue = function(self, k, v) saved[k] = v end}
        StorageMonitor.saveToXMLFile(g, xml, "k")
        minimal = saved
        m = newMonitor("silo")
        set(m, "pick", {4, 0}) set(m, "only", {"WHEAT", "CHAFF"}) set(m, "message", "Hi") set(m, "messageTime", 30)
        set(m, "connected", true) set(m, "mode", 2) set(m, "alerts", 3) set(m, "brightness", 1) set(m, "theme", 2)
        saved = {}
        StorageMonitor.saveToXMLFile(m, xml, "k")
        full = saved
        local store = saved
        local reader = {getValue = function(self, k, d) if store[k] == nil then return d end return store[k] end,
                        hasProperty = function(self, k) return store[k .. "#x"] ~= nil end}
        m2 = newMonitor("silo")
        StorageMonitor.loadFromXMLFile(m2, reader, "k")
        s2 = m2.spec_storageMonitor
    """)
    mn = lua.eval("minimal")
    check(mn["k#height"] is None and mn["k#title"] is None and mn["k#priceFillType"] is None and mn["k#message"] is None
          and mn["k#picked"] is False and mn["k#size"] == 2.4, "SET-070 a free-standing monitor saves no height; title, price alert and message only when set")
    f = lua.eval("full")
    check(f["k#pickX"] == 4 and f["k.only(1)#fillType"] == "CHAFF" and f["k#message"] == "Hi" and f["k#messageTime"] == 30,
          "SET-070 the pick as a spot, the products shown, the message and its time are saved")
    s2 = lua.eval("s2")
    check(list(s2.pick.values()) == [4, 0] and list(s2.only.values()) == ["WHEAT", "CHAFF"] and s2.message == "Hi" and s2.messageTime == 30
          and s2.connected is True and s2.mode == 2 and s2.alerts == 3 and s2.brightness == 1 and s2.theme == 2,
          "SET-070 and read back when the savegame loads")


def test_multiplayer_events():
    lua = rt("""
        sentToServer, broadcast = {}, {}
        NetworkUtil = {writeNodeObject = function(s, o) table.insert(s, o) end, readNodeObject = function(s) s.pos = (s.pos or 0) + 1 return s[s.pos] end}
        StorageMonitorSettingsEvent.sendEvent = nil
    """)
    # re-run the event file for its real sendEvent (the harness stubs it)
    import os
    lua.execute(open(os.path.join(R.ROOT, "scripts", "StorageMonitorSettingsEvent.lua"), encoding="utf-8").read())
    lua.execute("""
        g_client = {getServerConnection = function() return {sendEvent = function(self, e) table.insert(sentToServer, e) end} end}
        m = newMonitor(false)
        set(m, "theme", 3)
        clientSent = #sentToServer
        g_server = {broadcastEvent = function(self, e, a, except, obj) table.insert(broadcast, {e = e, except = except}) end}
        set(m, "theme", 2)
        serverSent = #broadcast
        -- the server gets a client's change: applies it and passes it on to the others
        local settings = m:getStorageMonitorSettings() settings.brightness = 5
        local event = StorageMonitorSettingsEvent.new(m, settings)
        local stream = {}
        event:writeStream(stream, nil)
        local incoming = StorageMonitorSettingsEvent.emptyNew()
        sender = {getIsServer = function() return false end}
        incoming:readStream(stream, sender)
        applied = m.spec_storageMonitor.brightness
        forwardedOk = broadcast[#broadcast].except == sender and broadcast[#broadcast].e.settings.brightness == 5
        -- a client gets the server's: applies it, sends nothing
        local before = #broadcast
        local stream2 = {}
        StorageMonitorSettingsEvent.new(m, m:getStorageMonitorSettings()):writeStream(stream2, nil)
        StorageMonitorSettingsEvent.emptyNew():readStream(stream2, {getIsServer = function() return true end})
        noEcho = #broadcast == before
        g_server, g_client = nil, nil
    """)
    g = lua.globals()
    check(g.clientSent == 1 and g.serverSent == 1, "SET-071 a change goes to the server (client) or to every player (server)")
    check(g.applied == 5 and g.forwardedOk,
          "SET-071 the server applies a player's change and passes it on to the others")
    check(g.noEcho, "SET-071 a player applies the server's change without sending it again")
    # the server's history sample travels as a StorageMonitorGraphEvent: written on the server, read on a player's game
    lua.execute("""
        local gs = {}
        StorageMonitorGraphEvent.new(m, "4.0,0.0", {t = 120.5, v = 600, cap = 1000}, true):writeStream(gs, nil)
        StorageMonitorGraphEvent.new(m, "4.0,0.0", {t = 121, v = 640}, false):writeStream(gs, nil)
        StorageMonitorGraphEvent.emptyNew():readStream(gs, {getIsServer = function() return true end})
        StorageMonitorGraphEvent.emptyNew():readStream(gs, {getIsServer = function() return true end})
        gh = m.spec_storageMonitor.serverHistory
    """)
    gh = g.gh
    check(gh is not None and gh.key == "4.0,0.0" and len(gh.graph) == 2 and gh.graph[1].t == 120.5 and gh.graph[1].v == 600
          and gh.graph[1].cap == 1000 and gh.graph[2].v == 640 and gh.graph[2].cap is None,
          "HIST-031 a sample event read on a player's game puts the sample into the server's history (key, time, value, capacity)")


# ---------------------------------------------------------------------------------------------------------------
# KEY and MOUNT
# ---------------------------------------------------------------------------------------------------------------

def test_trigger_and_info():
    lua = rt("""
        added, removed = 0, 0
        g_currentMission.activatableObjectsSystem = {addActivatable = function() added = added + 1 end,
                                                     removeActivatable = function() removed = removed + 1 end}
        addTrigger = function() end
        removeTrigger = function() end
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        spec.playerTrigger = newNode(0, 0, 1)
        spec.activatable = StorageMonitorActivatable.new(m)
        text = spec.activatable.activateText
        m:storageMonitorTriggerCallback(1, 12345, true, false, false)
        stranger = added
        m:storageMonitorTriggerCallback(1, g_localPlayer.rootNode, true, false, false)
        active = StorageMonitor.activeMonitor == m
        spec.activatable:run()
        opened = StorageMonitor.pendingDialog ~= nil
        m:storageMonitorTriggerCallback(1, g_localPlayer.rootNode, false, true, false)
        left = StorageMonitor.activeMonitor == nil
        frame()
        info = {}
        StorageMonitor.updateInfo(m, function(self, t) end, info)
        spec.target = nil
        info2 = {}
        StorageMonitor.updateInfo(m, function(self, t) end, info2)
    """)
    g = lua.globals()
    check(g.text == "Monitor settings" and g.stranger == 0 and g.added == 1 and g.active and g.opened and g.removed == 1 and g.left,
          "KEY-001 the local player walking in gets Monitor settings, its menu and the keys; walking out takes them away")
    i1, i2 = g.info[1], g.info2[1]
    check(i1.title == "Showing" and i1.text == "Multifruit Silo" and i2.text == "No storage nearby", "KEY-002 the info box")


def test_page_and_screen_keys():
    lua = rt("""
        StorageMonitor.registerActionEvents()
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        frame()
        StorageMonitor.activeMonitor = m
        frame()
        screenKeys = actionActive["STORAGE_MONITOR_PREV_SCREEN"] == nil or actionActive["STORAGE_MONITOR_PREV_SCREEN"]
        pageKeys = actionActive["STORAGE_MONITOR_PAGE_UP"]
        -- 3 pages: round from the last to the first
        local levels = {}
        for i = 1, 100 do levels[i] = i * 10 end
        sNear.fillLevels = levels
        StorageMonitor.refreshStorageMonitorData(m)
        pages = spec.layout.pages
        StorageMonitor.onActionPageUp() wrapUp = spec.page
        StorageMonitor.onActionPageDown() wrapDown = spec.page
        -- the slideshow waits while the pages are held
        set(m, "slides", {{4, 0}, {30, 0}}) set(m, "slideTime", 2)
        StorageMonitor.onActionPageDown()
        local before = spec.slideIndex
        for i = 1, 700 do for _, l in ipairs(listeners) do l:update(16) end end
        heldSlide = spec.slideIndex == before
        for i = 1, 2000 do for _, l in ipairs(listeners) do l:update(16) end end
        movedLater = spec.slideIndex ~= before
    """)
    g = lua.globals()
    check(g.screenKeys is True and g.pageKeys is False, "KEY-022 KEY-012 at a monitor with one page: the screen keys, not the page keys")
    check(g.pages == 2 and g.wrapUp == 2 and g.wrapDown == 1, "KEY-010 Page Up from the first page goes to the last, and round")
    check(g.heldSlide and g.movedLater, "KEY-011 the slideshow waits while the pages are held")


def test_screen_keys():
    lua = rt("""
        sent = 0
        StorageMonitorSettingsEvent.sendEvent = function(p, s, no) if not no then sent = sent + 1 end end
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        frame()
        StorageMonitor.activeMonitor = m
        list = StorageMonitor.pickList(spec.candidates)
        lastName = list[#list].name
        -- from no current one: the last (previous) or the first (next)
        spec.target = nil
        StorageMonitor.onActionPrevScreen() fromNone = spec.target.name
        StorageMonitor.onActionNextScreen() wrapped = spec.target.name
        sentBefore = sent
        -- a slideshow: its screens, for this player only
        set(m, "slides", {{4, 0}, {30, 0}, {16, 0}}) set(m, "slideTime", 2)
        m:rescanStorageMonitor()
        spec.slideTimer = 5000
        local s0 = sent
        StorageMonitor.onActionNextScreen() n1 = spec.target.name timer = spec.slideTimer
        StorageMonitor.onActionPrevScreen() StorageMonitor.onActionPrevScreen() p2 = spec.target.name
        slideSent = sent - s0
    """)
    g = lua.globals()
    check(g.fromNone == g.lastName and g.wrapped == "Multifruit Silo", "KEY-021 from no current one the last; round from the last to the first")
    check(g.sentBefore >= 2, "KEY-021 picking by key is a setting everyone sees")
    check(g.n1 == "Grain Silo" and g.timer == 0 and g.p2 == "Multifruit Silo B" and g.slideSent == 0,
          "KEY-020 in a slideshow its next and previous screens, for this player only, the timer restarted")


def test_keys_error():
    lua = rt("""
        m = newMonitor(false)
        StorageMonitor.updateActionEvents = function() error("keys boom") end
        ok1 = pcall(frame)
        ok2 = pcall(frame)
        ok3 = pcall(frame)
        n = 0
        for _, l in ipairs(logs) do if string.find(l, "monitor keys switched off after the error above", 1, true) then n = n + 1 end end
    """)
    g = lua.globals()
    check(not g.ok1 and g.ok2 and g.ok3 and g.n == 1 and lua.eval("StorageMonitor.keysFailed") is True,
          "KEY-031 an error in the keys reaches the log once, then the keys are switched off")


def test_size_texts():
    lua = rt("""
        m = newMonitor("silo")
        StorageMonitor.openSize(m) StorageMonitor.openPendingDialog()
        siloText = dialogs[#dialogs].text
        sizes = dialogs[#dialogs].options
        g2 = newMonitor("ground")
        StorageMonitor.openSize(g2) StorageMonitor.openPendingDialog()
        groundText = dialogs[#dialogs].text
        set(g2, "size", 0.1) small = g2.spec_storageMonitor.mountWidth
        widths = {}
        for i, w in ipairs(StorageMonitor.SIZE_WIDTHS) do widths[i] = w end
        g2.spec_storageMonitor.maxWidth = 1.0
        allowed = StorageMonitor.allowedWidths(g2.spec_storageMonitor)
    """)
    g = lua.globals()
    check("It grows upwards from its bottom edge." in g.siloText and "It grows from the ground." in g.groundText,
          "MOUNT-003 the size text says how it grows")
    check(list(g.widths.values()) == [0.8, 1.2, 1.6, 2.0, 2.4, 3.0, 3.6, 4.2, 4.8, 6.0, 7.2, 8.4, 9.6, 12.0]
          and list(g.sizes.values())[0] == "0.8 m wide, 0.5 m high" and abs(g.small - 0.8) < 1e-9,
          "MOUNT-001 the sizes, as <w> m wide, <h> m high; below the smallest is the smallest")
    check(list(g.allowed.values()) == [0.8], "MOUNT-001 a model offers the sizes up to its largest")
    lua.execute("""
        m3 = newMonitor("silo")
        m3.spec_storageMonitor.maxWidth = math.max(m3.spec_storageMonitor.width, 1.0)
        allowed3 = StorageMonitor.allowedWidths(m3.spec_storageMonitor)
    """)
    check(list(lua.eval("allowed3").values())[-1] == 2.4, "MOUNT-001 never less than the width it is bought at")
    lua.execute("""
        local xml = {getValue = function(self, k, d)
            if k == "placeable.storageMonitor#maxWidth" then return 1.0 end
            if k == "placeable.storageMonitor#width" then return 2.4 end
            return d end}
        local probe = {xmlFile = xml, rootNode = newNode(0, 0, 0), isClient = false,
                       setStorageMonitorSize = StorageMonitor.setStorageMonitorSize}
        StorageMonitor.onLoad(probe)
        loadedMax = probe.spec_storageMonitor.maxWidth
    """)
    check(lua.eval("loadedMax") == 2.4, "MOUNT-001 the largest width is never less than the bought width")
    lua.execute("""
        m4 = newMonitor("silo")
        set(m4, "height", 0.1) low = m4.spec_storageMonitor.mountBottom
    """)
    check(abs(lua.eval("low") - 0.5) < 1e-9, "MOUNT-010 a height below the lowest is the lowest")


def test_more_entries():
    lua = rt("""
        theirShed = placeable("Their Shed", 3, 0, 2)
        theirShed.spec_objectStorage = {numStoredObjects = 1, capacity = 10, objectInfos = {}}
        theirPen = placeable("Their Pen", 3, 1, 2)
        theirPen.spec_husbandryAnimals = {}
        theirPen.spec_husbandryFood = {fillLevels = {[100] = 10}, capacity = 100}
        -- a production of the game's list the walk can't see: named after its point, else its building
        local function point(owner, name)
            local pp = {owningPlaceable = owner, storage = makeStorage({[100] = 1, [101] = 1}, nil, {[100] = 10, [101] = 10}, 7, 7),
                inputFillTypeIds = {[101] = true}, outputFillTypeIds = {[100] = true}}
            if name ~= nil then function pp:getName() return name end end
            return pp
        end
        hidden1 = placeable("Hidden Building", 7, 7)
        hidden2 = placeable("Other Building", 8, 8)
        -- another farm's pen whose storage is open to everyone
        openPen = placeable("Their Open Pen", 3, 2, 2)
        openPen.spec_husbandry = {storage = makeStorage({[100] = 10}, 1000, {}, 3, 2, 0)}
        for _, p in ipairs({theirShed, theirPen, openPen, hidden1, hidden2}) do table.insert(g_currentMission.placeableSystem.placeables, p) end
        local pp1, pp2 = point(hidden1, "Point Name"), point(hidden2, nil)
        g_currentMission.productionChainManager = {getProductionPointsForFarmId = function() return {pp1, pp2} end}
        m = newMonitor(false)
        list = entryNames(m)
        roles = nil
        for _, c in ipairs(StorageMonitor.collectStorageCandidates(m)) do if c.name == "Point Name" then roles = c.roles kind = c.kind end end
    """)
    names = lua.eval("list").split("|")
    check("Their Shed" not in names and "Their Pen" not in names, "STORE-002 another farm's shed and pen are no entries: %s" % names)
    check("Their Open Pen" not in names, "STORE-002 another farm's pen is no entry, also when its storage is open to everyone: %s" % names)
    check("Point Name" in names and "Other Building" in names and lua.eval("kind") == "production",
          "STORE-021 a listed production the walk did not find: its own entry, named after its point, else its building")
    roles = lua.eval("roles")
    check(roles[101] == "in" and roles[100] == "out", "STORE-021 with the roles of its inputs and outputs")


def test_more_list_drawing():
    lua = rt(PROD_WORLD, """
        pickName(m, "Bakery")
        -- chaff has no HUD image: a square in its color
        square = false
        for _, b in ipairs(barList()) do
            if math.abs(b.u0 - 0.070) < 1e-6 and isColor(b, StorageMonitor.colorForName("CHAFF")) and math.abs((b.u1 - b.u0) - (b.v1 - b.v0)) < 1e-6 then square = true end
        end
        -- two columns: a thin fill bar under each row
        for i = 1, 12 do pp = bakery.spec_productionPoint.productionPoint pp.storage.fillLevels[i] = i * 10 pp.storage.capacities[i] = 1000 end
        StorageMonitor.refreshStorageMonitorData(m) frame()
        local rowH = spec.layout.rowH
        thin = 0
        for _, b in ipairs(barList()) do
            if math.abs((b.v1 - b.v0) - math.max(0.003, rowH * 0.09)) < 1e-6 and isColor(b, C("track")) then thin = thin + 1 end
        end
        count = spec.snapshot.count
    """)
    check(lua.eval("square"), "DISP-021 a product without an icon shows a square in its color")
    check(lua.eval("thin") == lua.eval("count"), "DISP-022 a thin fill bar under each row (%s of %s)" % (lua.eval("thin"), lua.eval("count")))


def test_nearest_drawn():
    lua = rt("""
        StorageMonitor.instances = {}
        mons = {}
        for i = 1, 10 do
            local mon = newMonitor(false)
            local s = mon.spec_storageMonitor
            nodes[s.screenNode] = {(10 - i) * 2, 2, 0}
            s.frame = nil s.faces[1].frame = nil
            table.insert(mons, mon)
        end
        frame()
        drawnIdx = {}
        for i, mon in ipairs(mons) do if mon.spec_storageMonitor.faces[1].barUsed > 0 then table.insert(drawnIdx, i) end end
    """)
    idx = list(lua.eval("drawnIdx").values())
    check(idx == [3, 4, 5, 6, 7, 8, 9, 10], "DISP-082 the nearest 8 are drawn: %s" % idx)


def test_more_panels():
    lua = rt("""
        m = newMonitor(false)
        -- more stored than the capacity counts: the pieces are scaled to the amount stored
        sNear.capacity = nil
        sNear.capacities = {[100] = 50000}
        StorageMonitor.refreshStorageMonitorData(m) frame()
        local wheat = nil
        for _, b in ipairs(barsAt(0.234, 0.236)) do if isColor(b, StorageMonitor.colorForName("WHEAT")) then wheat = b end end
        wheatW = wheat.u1 - wheat.u0
        used = m.spec_storageMonitor.snapshot.used
    """)
    check(abs(lua.eval("wheatW") - 1.11 * 100000 / lua.eval("used")) < 1e-6, "KIND-002 scaled to the amount stored when that is more")
    lua = rt(R.KINDS, """
        show("Bakery")
        sq = {}
        for _, b in ipairs(barList()) do
            if math.abs((b.u1 - b.u0) - 0.016) < 1e-6 and math.abs((b.v1 - b.v0) - 0.016) < 1e-6 then
                table.insert(sq, (isColor(b, C("ok")) and "ok") or (isColor(b, C("warn")) and "warn") or (isColor(b, C("dim")) and "dim") or (isColor(b, C("full")) and "full") or "?")
            end
        end
        show("Bunker Silo")
        singleBar = #barsAt(0.234, 0.236, "warn")
        show("Bunker Row")
        cellBars = #barsAt(0.16, 0.33, "ok") + #barsAt(0.16, 0.33, "accent")
    """)
    sq = sorted(lua.eval("sq").values())
    check(sq == ["dim", "ok", "warn"], "KIND-011 a square per line in its state's color: %s" % sq)
    check(lua.eval("singleBar") == 1 and lua.eval("cellBars") == 2, "KIND-031 a bar for one bunker and one per cell")
    lua = rt(R.KINDS2, """
        g_i18n.hasText = function(self, k) return k == "finance_harvestIncome" end
        g_i18n.getText = function(self, k) return "Harvest income" end
        show("My farm's money")
        gameName = T("Harvest income") ~= nil
        plus = isColor(T("+$42,000"), C("ok"))
        local minus = nil
        for _, d in ipairs(drawn) do local _, v = uv(d) if d.text == "-$150,000" and v > 0.4 then minus = d end end
        minusRed = isColor(minus, C("full"))
        local full, part = nil, nil
        for _, b in ipairs(barList()) do
            if math.abs(b.u0 - 0.700) < 1e-6 and isColor(b, C("full")) and (full == nil or b.u1 > full.u1) then full = b end
        end
        biggest = full ~= nil and math.abs(full.u1 - 1.170) < 1e-6
        set(m, "only", {"WHEAT"}) StorageMonitor.refreshStorageMonitorData(m)
        allLines = m.spec_storageMonitor.snapshot.count
    """)
    check(lua.eval("gameName") and lua.eval("plus") and lua.eval("minusRed") and lua.eval("biggest"),
          "KIND-051 the game's category name, +amounts green, -amounts red, a bar against the biggest")
    check(lua.eval("allLines") == 3, "KIND-052 the money screen shows all its categories whatever products are picked")


def test_alerts_forgotten():
    lua = rt("""
        notes = {}
        FSBaseMission = {INGAME_NOTIFICATION_CRITICAL = 7}
        g_currentMission.addIngameNotification = function(self, kind, text) table.insert(notes, text) end
        m = newMonitor(false)
        spec = m.spec_storageMonitor
        set(m, "alerts", 3) m:rescanStorageMonitor()
        StorageMonitor.refreshStorageMonitorData(m)
        set(m, "alerts", 1) StorageMonitor.refreshStorageMonitorData(m)
        forgotten = next(spec.alertKnownBy) == nil and #spec.alertList == 0
        sNear.fillLevels[100] = 950000
        set(m, "alerts", 3) StorageMonitor.refreshStorageMonitorData(m)
        afterOn = #notes
    """)
    check(lua.eval("forgotten") and lua.eval("afterOn") == 0,
          "ALERT-011 alerts off forget what was known: switched on again, the first reading announces nothing")


def test_menu_without_entry():
    lua = rt("""
        g_currentMission.placeableSystem.placeables = {}
        g_currentMission.storageSystem = {getLoadingStations = function() return {} end, getUnloadingStations = function() return {} end}
        StorageMonitor.FARM_SCREENS = {}
        m = newMonitor(false)
        StorageMonitor.openSettings(m) StorageMonitor.openPendingDialog()
        text = dialogs[#dialogs].text
        first = dialogs[#dialogs].options[1]
    """)
    check(lua.eval("text") == "Showing: No storage nearby" and lua.eval("first") == "Pick the storage (now: No storage nearby)",
          "SET-001 without an entry: No storage nearby")


def test_bars_stay_on_resize():
    lua = rt("""
        m = newMonitor("silo")
        frame()
        local function snap() local out = {} for _, b in ipairs(barList()) do table.insert(out, string.format("%.5f,%.5f,%.5f,%.5f", b.u0, b.v0, b.u1, b.v1)) end return table.concat(out, ";") end
        before = snap()
        set(m, "size", 4.8) frame()
        after = snap()
    """)
    check(lua.eval("before") == lua.eval("after") and lua.eval("before") != "",
          "MOUNT-004 the bars keep their place on the screen node, which grows with the mount")


def run():
    for t in (test_entries, test_station_storages, test_kinds_of_entries, test_beehives_entry, test_the_one_shown,
              test_connected_only_accessible, test_contents, test_all_silos, test_colors_of_products,
              test_header, test_reading_and_empty, test_list_sizes, test_one_column_list, test_columns_list,
              test_names_shortened_once, test_pages, test_single_big, test_bars, test_icons, test_themes, test_brightness,
              test_level_colors, test_numbers, test_server_draws_nothing, test_reading_distance, test_text_state,
              test_read_intervals, test_draw_error_resets_text,
              test_capacity_panel, test_capacity_rates, test_production_panel, test_production_runs_out, test_pen_panel,
              test_pen_food, test_bunker_panels, test_shed_panel, test_beehive_panel, test_money_panel,
              test_alerts_of_kinds, test_alerts_more, test_alert_footer, test_alert_messages,
              test_rate_samples, test_rate_in_list, test_history_per_screen, test_graph, test_shed_and_money_graph,
              test_server_history,
              test_menu_entries, test_menu_boards_and_message, test_menu_marks_and_dialogs, test_pick_list,
              test_products_shown, test_single_on_price_board, test_price_alert_menu, test_slideshow_menu,
              test_values_clamped, test_saving, test_multiplayer_events,
              test_trigger_and_info, test_page_and_screen_keys, test_screen_keys, test_keys_error, test_size_texts,
              test_more_entries, test_more_list_drawing, test_nearest_drawn, test_more_panels, test_alerts_forgotten,
              test_menu_without_entry, test_bars_stay_on_resize, test_alert_repeat, test_connected_through_unloading):
        try:
            t()
        except Exception as e:      # a broken test is a failure, the others still run
            check(False, "%s raised %s: %s" % (t.__name__, type(e).__name__, e))
