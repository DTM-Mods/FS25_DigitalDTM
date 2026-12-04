"""Spec tests of the screens of the whole farm: which there are, the boards (fields, weather, vehicles, contracts,
productions, pens, prices), whose farm they show and the message board (FARM-, FIELD-, WX-, FLEET-, CONTR-, PROD-,
PEN-, PRICE-). Run by tests/run_all.py."""
import run_tests as R
from run_tests import check
from spec_screen import REC


def rt(*snippets):
    lua = R.new_runtime()
    lua.execute(R.WORLD)
    lua.execute(R.FARM)
    lua.execute(REC)
    for s in snippets:
        lua.execute(s)
    return lua


def rows(lua, field="title"):
    return list(lua.eval("rowsOf('%s')" % field).values())


HELPERS = r"""
function rowsOf(field)
    local out = {}
    for _, r in ipairs(spec.snapshot.panel.rows) do table.insert(out, r[field] == nil and "nil" or r[field]) end
    return out
end
function rowBy(title) for _, r in ipairs(spec.snapshot.panel.rows) do if r.title == title then return r end end end
function refresh() StorageMonitor.boardCache = {} StorageMonitor.priceCache = nil StorageMonitor.refreshStorageMonitorData(m) frame() end
function cell(title) return T(title) end
"""


# ---------------------------------------------------------------------------------------------------------------
# FARM
# ---------------------------------------------------------------------------------------------------------------

def test_farm_screens_order():
    lua = rt(R.V14, HELPERS, """
        list = {}
        for _, c in ipairs(StorageMonitor.collectStorageCandidates(m)) do
            if StorageMonitor.FARM_KINDS[c.kind] ~= nil then table.insert(list, c.name) end
        end
    """)
    names = list(lua.eval("list").values())
    check(names == ["All silos of my farm", "My farm's money", "My fields", "Weather", "My vehicles", "My contracts", "All my animal pens",
                    "All my productions", "What my productions need", "When to sell", "Production profit", "Contracts to take",
                    "All farms", "Map of my fields", "Message board"],
          "FARM-001 all fifteen farm screens in their order: %s" % names)


def test_farm_screens_available():
    lua = rt(R.V14, HELPERS, """
        function kinds()
            local out = {}
            for _, c in ipairs(StorageMonitor.collectStorageCandidates(m)) do
                if StorageMonitor.FARM_KINDS[c.kind] ~= nil then out[c.kind] = true end
            end
            return out
        end
        all = kinds()
        local saved = {g_farmManager, g_fieldManager, g_currentMission.environment.weather, g_currentMission.vehicleSystem, g_missionManager}
        g_farmManager = nil noFarmManager = kinds() g_farmManager = saved[1]
        g_fieldManager = nil noFields = kinds() g_fieldManager = saved[2]
        g_currentMission.environment.weather = nil noWeather = kinds() g_currentMission.environment.weather = saved[3]
        g_currentMission.vehicleSystem = nil noVehicles = kinds() g_currentMission.vehicleSystem = saved[4]
        g_missionManager = nil noMissions = kinds() g_missionManager = saved[5]
        -- no silos, pens or productions of the farm
        g_currentMission.placeableSystem.placeables = {}
        g_currentMission.storageSystem = {getLoadingStations = function() return {} end, getUnloadingStations = function() return {} end}
        nothingBuilt = kinds()
    """)
    g = lua.globals()
    check(len(list(g.all.keys())) == 15, "FARM-002 everything there: all 15")
    check(not g.noFarmManager["finance"] and not g.noFarmManager["farms"] and g.noFarmManager["fields"], "FARM-002 money and all farms need the farm manager")
    check(not g.noFields["fields"] and not g.noFields["fieldMap"] and g.noFields["weather"], "FARM-002 my fields and the map need the field manager")
    check(not g.noWeather["weather"] and g.noWeather["fleet"], "FARM-002 the weather needs the game's weather")
    check(not g.noVehicles["fleet"] and g.noVehicles["contracts"], "FARM-002 my vehicles need the vehicle list")
    check(not g.noMissions["contracts"] and not g.noMissions["openContracts"] and g.noMissions["message"], "FARM-002 contracts need the mission manager")
    nb = g.nothingBuilt
    check(not nb["farm"] and not nb["sellPlan"] and not nb["allPens"] and not nb["allProductions"] and not nb["prodNeeds"]
          and not nb["profit"] and nb["message"] and nb["fields"],
          "FARM-002 silos, pens and productions only when the farm has them; the message board always")


def test_farm_screens_anywhere():
    lua = rt(HELPERS, """
        cands = StorageMonitor.collectStorageCandidates(m)
        spots = {}
        pens = 0
        for _, c in ipairs(cands) do
            if StorageMonitor.FARM_KINDS[c.kind] ~= nil then spots[c.kind] = c.anchor[1] end
            if c.kind == "allPens" then pens = #c.pens end
        end
        local f = nil
        for _, c in ipairs(cands) do if c.kind == "fields" then f = c end end
        chosen = StorageMonitor.choose(cands, {f.anchor[1], f.anchor[2]}).kind
    """)
    g = lua.globals()
    spots = dict(g.spots.items())
    check(g.pens == 2, "FARM-003 the farm's pens 400 m away are on its screen")
    check(len(set(spots.values())) == len(spots) and all(v < -1000000 for v in spots.values()) and g.chosen == "fields",
          "FARM-003 each farm screen has its own fixed spot and a pick of it stays: %s" % spots)


def test_boards_have_no_extras():
    lua = rt(R.V14, HELPERS, """
        showScreen("fleet")
        set(m, "mode", 2) set(m, "only", {"WHEAT"}) m:rescanStorageMonitor()
        local env = g_currentMission.environment
        StorageMonitor.refreshStorageMonitorData(m)
        env.dayTime = env.dayTime + 3600000
        StorageMonitor.refreshStorageMonitorData(m) frame()
        s = spec.snapshot
        plain = s.board and not s.prices and s.rate == nil and s.graph == nil and s.single == nil and s.count == 2
            and s.allItems == nil
    """)
    check(lua.eval("plain"), "FARM-010 PRICE-013 a board: rows, no rates, no price board, no graph; products shown don't change it")


def test_board_sort():
    lua = rt(HELPERS, """
        local function v(id, name)
            local x = {id = id, typeName = "tractor", propertyState = 1}
            function x:getFullName() return name end
            function x:getOwnerFarmId() return 1 end
            function x:getIsControlled() return false end
            return x
        end
        g_currentMission.vehicleSystem.vehicles = {v(1, "Zetor"), v(2, "Belarus"), v(3, "Massey")}
        showScreen("fleet")
        order = rowsOf("title")
    """)
    check(list(lua.eval("order").values()) == ["Belarus", "Massey", "Zetor"], "FARM-011 rows of the same rank and order by title")


def test_empty_boards():
    lua = rt(R.V14, HELPERS, """
        function emptyText(kind, prepare)
            showScreen(kind)
            prepare()
            refresh()
            return drawn
        end
        found = {}
        local function grab(kind, prepare, text)
            emptyText(kind, prepare)
            found[kind] = T(text) ~= nil
        end
        grab("fleet", function() g_currentMission.vehicleSystem.vehicles = {} end, "Your farm has no vehicles")
        grab("contracts", function() g_missionManager.getMissionsByFarmId = function() return {} end end, "No contracts running")
        grab("allPens", function() spec.target.pens = {} end, "Your farm has no animal pens")
        grab("allProductions", function() spec.target.productions = {} end, "Your farm has no productions")
        grab("prodNeeds", function() spec.target.productions = {} end, "Your farm has no productions")
        grab("profit", function() spec.target.productions = {} end, "No production line is switched on")
        grab("sellPlan", function() spec.target.sources = {} end, "Nothing in your silos sells anywhere")
        grab("openContracts", function() g_missionManager.missions = {} end, "No contracts to take right now")
        grab("weather", function() weather.getNextWeatherType = function() return nil end end, "No forecast")
        grab("farms", function() g_farmManager.getFarms = function() return {} end end, "No farms")
        grab("fields", function() for _, f in ipairs(fields) do f.farmland.owner = 2 end end, "Your farm has no fields")
        grab("fieldMap", function() end, "Your farm has no fields")
    """)
    found = dict(lua.eval("found").items())
    check(all(found.values()) and len(found) == 12, "FARM-012 every empty board says what is missing: %s" % [k for k, v in found.items() if not v])


def test_board_rows_drawn():
    lua = rt(HELPERS, """
        showScreen("fleet")
        heads = T("VEHICLE") ~= nil and T("STATUS") ~= nil and T("FUEL") ~= nil
        local d = T("Fendt 942")
        titleU = uv(d)
        local sub = T("Helper working")
        subU = uv(sub)
        local value = T("5%")
        valueU = uv(value) valueAlign = value.align
        ratioBars = #barsAt(0.45, 0.6, nil)
        local bar = nil
        for _, b in ipairs(barList()) do if math.abs(b.u0 - 1.030) < 1e-6 then bar = b end end
        barOk = bar ~= nil
        -- ten vehicles: two columns, the first and last heads over each, no middle text
        local list = {}
        for i = 1, 12 do
            local x = {id = i, typeName = "tractor", propertyState = 1}
            function x:getFullName() return "Tractor " .. i end
            function x:getOwnerFarmId() return 1 end
            function x:getIsControlled() return false end
            function x:getConsumerFillUnitIndex(ft) return 1 end
            function x:getFillUnitFillLevel() return 200 end
            function x:getFillUnitCapacity() return 400 end
            table.insert(list, x)
        end
        g_currentMission.vehicleSystem.vehicles = list
        refresh()
        cols = spec.layout.cols
        local n, s = 0, 0
        for _, dd in ipairs(drawn) do if dd.text == "VEHICLE" then n = n + 1 end if dd.text == "STATUS" or dd.text == "Parked" then s = s + 1 end end
        vehicleHeads, middle = n, s
        thin = 0
        for _, b in ipairs(barList()) do if isColor(b, C("ok")) and b.v0 > 0.45 and b.v1 - b.v0 < 0.01 then thin = thin + 1 end end
    """)
    g = lua.globals()
    check(g.heads and abs(g.titleU - 0.120) < 1e-6 and abs(g.subU - 0.585) < 1e-6 and abs(g.valueU - 1.535) < 1e-6
          and g.valueAlign == 2 and g.barOk, "FARM-013 one column: heads, title, middle text, a bar, the value on the right")
    check(g.cols == 2 and g.vehicleHeads == 2 and g.middle == 0 and g.thin == 12,
          "FARM-013 two columns: first and last heads over each, a thin bar under every row (%s, %s, %s, %s)"
          % (g.cols, g.vehicleHeads, g.middle, g.thin))


def test_board_flags():
    lua = rt(HELPERS, """
        addFillType(152, "WATER", "Water")
        g_currentMission.environment.timeAdjustment = 1
        local pp = bakery.spec_productionPoint.productionPoint
        pp.inputFillTypeIds = {[150] = true, [152] = true}
        pp.storage.fillLevels[152] = 100
        pp.storage.capacities[152] = 1000
        pp.productions[1].cyclesPerHour = 1
        pp.productions[1].inputs = {{type = 150, amount = 1}, {type = 152, amount = 1}}
        showScreen("prodNeeds")
        local function stripes(colorName)
            local n = 0
            for _, b in ipairs(barList()) do if math.abs(b.u1 - 0.050) < 1e-6 and math.abs((b.u1 - b.u0) - 0.010) < 1e-6 and isColor(b, C(colorName)) then n = n + 1 end end
            return n
        end
        StorageMonitor.clock = 100 frame() redOn, amberOn = stripes("full"), stripes("warn")
        StorageMonitor.clock = 700 frame() redOff, amberOff = stripes("full"), stripes("warn")
    """)
    g = lua.globals()
    check(g.redOn == 1 and g.redOff == 0 and g.amberOn == 1 and g.amberOff == 1,
          "FARM-014 a stripe left of a row to act on; an urgent one blinks (%s %s %s %s)" % (g.redOn, g.redOff, g.amberOn, g.amberOff))


def test_board_top_panel():
    lua = rt(HELPERS, """
        showScreen("fields")
        label = T("READY TO HARVEST")
        big = T("1")
        cells = {}
        for _, name in ipairs({"Fields", "Area", "Harvest worth", "To sow", "Need work", "Withered"}) do
            local d = T(name)
            if d ~= nil then local u, v = uv(d) table.insert(cells, string.format("%.3f,%.3f", u, v)) end
        end
        -- a long label shrinks, at most down to 0.019, before it is shortened
        g_i18n.hasText = function(self, k) return k == "storageMonitor_readyCaps" end
        g_i18n.getText = function(self, k) return "READY TO HARVEST ON THIS FARM!" end
        refresh()
        local d = TP("READY TO HARVEST")
        shrunk = d.size / SCALE
        -- at 0.032 only 16 of its 30 characters would fit; shrunk, all of them do
        whole = d.text == "READY TO HARVEST ON THIS FARM!"
        wholeText = d.text
        -- every label that fits at 0.019 or more is drawn whole (an exact fit would leave some a hair too wide)
        cutLabels = {}
        for n = 17, 30 do
            local s = string.sub("READY TO HARVEST ON THIS FARM!", 1, n)
            g_i18n.getText = function(self, k) return s end
            refresh()
            local dn = TP(string.sub(s, 1, 10))
            if dn.text ~= s then table.insert(cutLabels, dn.text) end
        end
        g_i18n.getText = function(self, k) return string.rep("VERYLONGWORD ", 6) end
        refresh()
        local d2 = TP("VERYLONG")
        tiny = d2.size / SCALE
        cut = string.sub(d2.text, -2) == ".."
    """)
    g = lua.globals()
    cells = list(g.cells.values())
    us = sorted(set(c.split(",")[0] for c in cells))
    vs = sorted(set(c.split(",")[1] for c in cells))
    check(g.label is not None and lua.eval("isColor(big, C('ok'))") and len(cells) == 6 and len(us) == 2 and len(vs) == 3,
          "FARM-015 a label, the big number in its color and six cells in two columns: %s" % cells)
    check(0.019 < g.shrunk < 0.032 and g.whole, "FARM-015 a long label shrinks (%.4f) until it fits whole: %s" % (g.shrunk, g.wholeText))
    cut = list(g.cutLabels.values())
    check(cut == [], "FARM-015 every label of 17 to 30 letters that fits at 0.019 is drawn whole, none cut by a letter: %s" % cut)
    check(abs(g.tiny - 0.019) < 1e-9 and g.cut, "FARM-015 a label too wide even at 0.019 is shortened (%.4f)" % g.tiny)


def test_board_reads():
    lua = rt(R.V14, HELPERS, """
        StorageMonitor.boardCache = {}
        fleetReads, contractReads, farmReads = 0, 0, 0
        local rf = StorageMonitor.readFleet
        StorageMonitor.readFleet = function(...) fleetReads = fleetReads + 1 return rf(...) end
        local rc = StorageMonitor.readContracts
        StorageMonitor.readContracts = function(...) contractReads = contractReads + 1 return rc(...) end
        local rfa = StorageMonitor.readFarms
        StorageMonitor.readFarms = function(...) farmReads = farmReads + 1 return rfa(...) end
        m2 = newMonitor(false)
        showScreen("fleet")
        local c = nil
        for _, x in ipairs(StorageMonitor.collectStorageCandidates(m2)) do if x.kind == "fleet" then c = x end end
        set(m2, "pick", {c.anchor[1], c.anchor[2]}) m2:rescanStorageMonitor()
        for i = 1, 3 do StorageMonitor.refreshStorageMonitorData(m) StorageMonitor.refreshStorageMonitorData(m2) end
        fleet1 = fleetReads
        StorageMonitor.clock = StorageMonitor.clock + 10000
        StorageMonitor.refreshStorageMonitorData(m)
        fleet2 = fleetReads
        showScreen("contracts")
        local before = contractReads
        for i = 1, 3 do StorageMonitor.refreshStorageMonitorData(m) end
        contracts = contractReads - before
        showScreen("farms")
        local fb = farmReads
        for i = 1, 3 do StorageMonitor.refreshStorageMonitorData(m) end
        farms = farmReads - fb
    """)
    g = lua.globals()
    check(g.fleet1 == 1 and g.fleet2 == 2, "FARM-016 vehicles read once for all monitors, again after 10 s (%s, %s)" % (g.fleet1, g.fleet2))
    check(g.farms == 0, "FARM-016 all farms is read at most every 10 s too")
    check(g.contracts == 3, "FARM-016 the other boards are read at each reading")


def test_owner_farm_fallbacks():
    lua = rt(HELPERS, """
        FarmManager = {SPECTATOR_FARM_ID = 0}
        function m:getOwnerFarmId() return 0 end         -- the spectators
        g_localPlayer.farmId = 1
        seen = nil
        local rf = StorageMonitor.readFleet
        StorageMonitor.readFleet = function(farmId) seen = farmId return rf(farmId) end
        showScreen("fleet")
        spectatorOwned = seen
        g_localPlayer = nil
        g_currentMission.getFarmId = function() return 7 end
        StorageMonitor.boardCache = {}
        StorageMonitor.refreshStorageMonitorData(m)
        missionFarm = seen
        g_currentMission.getFarmId = nil
        StorageMonitor.boardCache = {}
        StorageMonitor.refreshStorageMonitorData(m)
        farmOne = seen
    """)
    g = lua.globals()
    check(g.spectatorOwned == 1 and g.missionFarm == 7 and g.farmOne == 1,
          "FARM-020 without an owner: the player's farm, else the mission's, else farm 1 (%s %s %s)" % (g.spectatorOwned, g.missionFarm, g.farmOne))


def test_all_farms():
    lua = rt(HELPERS, """
        FarmManager = {SPECTATOR_FARM_ID = 0}
        -- farmland: two fields of farm 1 (10 + 2.5 ha), one of farm 2, a farmland of farm 1 without a field
        local owners = {[1] = 1, [2] = 1, [3] = 2, [4] = 1}
        g_farmlandManager = {getFarmlands = function() return {{id = 1, field = {areaHa = 10}}, {id = 2, field = {areaHa = 2.5}},
                                                              {id = 3, field = {areaHa = 4}}, {id = 4}} end,
                             getFarmlandOwner = function(self, id) return owners[id] end}
        -- vehicles: two of farm 1 (one leased), an implement of farm 1, one of farm 2
        VehiclePropertyState = {OWNED = 1, LEASED = 2, MISSION = 3}
        local function veh(farm, extra)
            local v = {typeName = "tractor", propertyState = 1}
            function v:getOwnerFarmId() return farm end
            function v:getIsControlled() return false end
            for k, x in pairs(extra or {}) do v[k] = x end
            return v
        end
        g_currentMission.vehicleSystem = {vehicles = {veh(1), veh(1, {propertyState = 2}), veh(1, {spec_attachable = {}}), veh(2)}}
        -- animals: 24 + 6 of farm 1, 10 of farm 2
        local function pen(farm, n)
            local p = {}
            function p:getOwnerFarmId() return farm end
            function p:getNumOfAnimals() return n end
            return p
        end
        g_currentMission.placeableSystem = {placeables = {pen(1, 24), pen(1, 6), pen(2, 10)}}
        local neighbors = {farmId = 2, name = "Neighbors", money = 900000}
        function neighbors:getColor() return {0.1, 0.2, 0.3} end
        g_farmManager = {getFarms = function() return {{farmId = 0, name = "Spectators", money = 0},
            {farmId = 1, name = "DTM", money = 450000}, neighbors, {farmId = 3}, {farmId = 4, name = "Broke", money = -1000}} end}
        g_localPlayer.farmId = 4                -- the player looking is of farm 4, the board is farm 1's
        panel = StorageMonitor.readFarms(1)
        sum = StorageMonitor.boardSummary(panel)
        cellsOf = {}
        for _, c in ipairs(sum.cells) do table.insert(cellsOf, c[1] .. "=" .. c[2] .. "/" .. c[3]) end
        -- first place, and a farm without a balance
        g_farmManager = {getFarms = function() return {{farmId = 1, name = "DTM", money = 450000}, {farmId = 3}} end}
        first = StorageMonitor.boardSummary(StorageMonitor.readFarms(1))
        none = StorageMonitor.boardSummary(StorageMonitor.readFarms(3))
    """)
    g = lua.globals()
    p = g.panel
    rows = [p.rows[i] for i in range(1, len(p.rows) + 1)]
    check([r.title for r in rows] == ["Neighbors", "DTM", "Broke (you)", "Farm 3"],
          "FARM-040 a row per farm but the spectators, the richest first, no balance last, '(you)' for the player's: %s"
          % [r.title for r in rows])
    check(rows[1].sub == "2 fields (12.5 ha)  2 vehicles  30 animals" and rows[0].sub == "1 field (4.0 ha)  1 vehicle  10 animals"
          and rows[3].sub == "0 fields (0.0 ha)  0 vehicles  0 animals",
          "FARM-040 fields on its farmland, its vehicles as My vehicles counts them, its animals, in the singular for 1: %s / %s"
          % (rows[1].sub, rows[0].sub))
    check(rows[0].value == "$900,000" and rows[1].value == "$450,000" and rows[2].value == "-$1,000" and rows[3].value == "--"
          and rows[1].valueColor == "accent" and rows[0].valueColor == "text" and rows[1].subColor == "text" and rows[0].subColor == "dim",
          "FARM-040 the balance as the value ('--' without), the board's farm in accent: %s" % [r.value for r in rows])
    check(list(rows[0].swatch.values()) == [0.1, 0.2, 0.3] and rows[1].swatch == "accent" and rows[2].swatch == "dim",
          "FARM-040 the farm's color as the square, else accent for the board's farm and dim for the others")
    check(rows[0].ratio == 1 and abs(rows[1].ratio - 0.5) < 1e-9 and rows[2].ratio == 0 and rows[3].ratio is None,
          "FARM-040 the bar is the balance over the richest one's, none below 0: %s" % [r.ratio for r in rows])
    s = g.sum
    check(s.label == "MY PLACE" and s.big == "#2" and s.bigColor == "accent" and s.note == "of 4 farms"
          and list(g.cellsOf.values()) == ["My balance=$450,000/accent", "Richest=Neighbors/text", "Farms=4/text"]
          and list(s.heads.values()) == ["FARM", "FIELDS  VEHICLES  ANIMALS", "BALANCE"],
          "FARM-041 MY PLACE #2 of 4 farms, my balance, the richest, the farms, the heads: %s %s" % (s.big, list(g.cellsOf.values())))
    check(g.first.big == "#1" and g.first.bigColor == "ok" and g.none.cells[1][2] == "--",
          "FARM-041 green when first; '--' without a balance: %s %s" % (g.first.big, g.none.cells[1][2]))


def test_message_sizes():
    lua = rt(HELPERS, """
        showScreen("message")
        set(m, "message", "Short") frame()
        shortSize = T("Short").size / SCALE
        set(m, "message", string.rep("many words here ", 18)) frame()
        local d = TP("many")
        longSize = d.size / SCALE
        set(m, "message", "Supercalifragilisticexpialidocious" .. string.rep("X", 60)) frame()
        local w = TP("Super")
        shortened = string.sub(w.text, -2) == ".."
        width = getText3DWidth(w.size, w.text) / SCALE
        local u = uv(w)
        left = u
    """)
    g = lua.globals()
    check(abs(g.shortSize - 0.070) < 1e-9 and g.longSize < 0.070 and round(g.longSize, 3) in (0.060, 0.052, 0.045, 0.039, 0.034, 0.030),
          "FARM-031 the message at the largest size that fits (%s, %s)" % (g.shortSize, g.longSize))
    check(g.shortened and g.width <= 1.40 + 1e-9 and abs(g.left - 0.110) < 1e-6, "FARM-031 a word too long for a line is shortened with ..")


# ---------------------------------------------------------------------------------------------------------------
# FIELD
# ---------------------------------------------------------------------------------------------------------------

def test_crop_stages():
    lua = rt("""
        f = {minHarvestingGrowthState = 7, maxHarvestingGrowthState = 8, minPreparingGrowthState = 5, maxPreparingGrowthState = 6, cutState = 10}
        function f:getIsWithered(g) return g == 9 end
        noPrep = {minHarvestingGrowthState = 4, maxHarvestingGrowthState = 5, cutState = 10}
        function stage(fruit, g) local s, p = StorageMonitor.cropStage(fruit, g) return s .. ":" .. string.format("%.2f", p) end
        out = {stage(nil, 3), stage(f, 0), stage(f, 10), stage(f, 9), stage(f, 5), stage(f, 7), stage(f, 2), stage(f, 11), stage(noPrep, 2)}
    """)
    out = list(lua.eval("out").values())
    check(out == ["none:0.00", "none:0.00", "cut:0.00", "withered:1.00", "prepare:1.00", "ready:1.00", "growing:0.40", "withered:1.00",
                  "growing:0.50"], "FIELD-002 the stages of a crop: %s" % out)


STAGES = r"""
-- a fruit with prepare states: fields 1 to 7 with no crop, growing 40 %, growing 80 %, prepare, ready, harvested, withered
local fr = {index = 3, name = "SUGARBEET", fillType = {name = "SUGARBEET", title = "Sugar Beet", hudOverlayFilename = "hud_beet.png"},
    minHarvestingGrowthState = 7, maxHarvestingGrowthState = 8, minPreparingGrowthState = 5, maxPreparingGrowthState = 6, cutState = 10}
function fr:getIsWithered(g) return g == 9 end
fruits[3] = fr
local growth = {[100] = {0, 0}, [200] = {3, 2}, [300] = {3, 4}, [400] = {3, 5}, [500] = {3, 7}, [600] = {3, 10}, [700] = {3, 9}}
FSDensityMapUtil = {getFruitTypeIndexAtWorldPos = function(x, z) local s = growth[x] return s[1], s[2] end}
local function field(id)
    local f = {farmland = {id = id, owner = 1}, areaHa = 1, fieldState = {limeLevel = 1, plowLevel = 1, sprayLevel = 2, rollerLevel = 0, weedState = 0}}
    function f:getCenterOfFieldWorldPosition() return id * 100, 0 end
    function f:getId() return id end
    return f
end
fields = {}
for id = 1, 7 do table.insert(fields, field(id)) end
StorageMonitor.boardCache = {}
"""


def test_field_rows():
    lua = rt(HELPERS, STAGES, """
        showScreen("fields")
        titles = rowsOf("title")
        vals = rowsOf("value")
        colors = rowsOf("valueColor")
        swatch1 = rowBy("Field 1").swatch
        ratio1, ratio6, ratio2 = rowBy("Field 1").ratio, rowBy("Field 6  Sugar Beet").ratio, rowBy("Field 2  Sugar Beet").ratio
        icon = rowBy("Field 5  Sugar Beet").icon
        beetSwatch = rowBy("Field 5  Sugar Beet").swatch == StorageMonitor.colorForName("SUGARBEET")
        growingText = T("Growing 80%")
        growingDrawn = isColor(growingText, C("accent"))
        prepareDrawn = isColor(T("Prepare"), C("warn"))
        toSow = spec.snapshot.panel.toSow
    """)
    g = lua.globals()
    titles = list(g.titles.values())
    check(titles == ["Field 5  Sugar Beet", "Field 4  Sugar Beet", "Field 7  Sugar Beet", "Field 6  Sugar Beet", "Field 1",
                     "Field 3  Sugar Beet", "Field 2  Sugar Beet"],
          "FIELD-004 ready, prepare, withered, harvested, no crop, then growing, the most grown first: %s" % titles)
    check(list(g.vals.values()) == ["Harvest", "Prepare", "Withered", "Harvested", "No crop", "Growing 80%", "Growing 40%"]
          and list(g.colors.values()) == ["ok", "warn", "full", "dim", "dim", "accent", "accent"],
          "FIELD-003 the stage's text and color: %s" % list(g.vals.values()))
    check(g.growingDrawn and g.prepareDrawn, "FIELD-003 drawn in their colors")
    check(g.ratio1 is None and g.ratio6 is None and abs(g.ratio2 - 0.4) < 1e-9, "FIELD-003 a bar of the progress but for no crop and harvested")
    check(g.swatch1 == "track" and g.icon == "hud_beet.png" and g.beetSwatch, "FIELD-005 title, the crop's image and color; the track color without")
    check(g.toSow == 2, "FIELD-020 To sow counts fields with no crop or harvested")


def test_field_needs():
    lua = rt(HELPERS, """
        g_currentMission.missionInfo = {limeRequired = true, plowingRequiredEnabled = true, weedsEnabled = true}
        local f7 = fields[2].fieldState
        f7.limeLevel, f7.sprayLevel, f7.rollerLevel, f7.weedState, f7.plowLevel = 0, 1, 1, 1, 0
        local f12 = fields[1].fieldState
        f12.plowLevel, f12.sprayLevel, f12.rollerLevel = 0, 0, 1
        showScreen("fields")
        canola = rowBy("Field 7  Canola")
        wheat = rowBy("Field 12  Wheat")
        canolaSub, canolaColor = canola.sub, canola.subColor
        wheatSub = wheat.sub
        work = spec.snapshot.panel.work
        drawnAmber = isColor(TP("Lime, Fert"), C("warn"))
    """)
    g = lua.globals()
    check(g.canolaSub == "Lime, Fertilizer 50%, Roll, Weeds", "FIELD-010 a growing field: lime, fertilizer, roll, weeds, no plow: %s" % g.canolaSub)
    check(g.wheatSub == "Plow", "FIELD-010 a ready field: plow, no fertilizer or roll: %s" % g.wheatSub)
    check(g.canolaColor == "warn" and g.drawnAmber and g.work == 2, "FIELD-011 what a field needs is amber, joined with , and counts as work")
    lua = rt(HELPERS, """
        g_i18n.getArea = function(self, ha) return ha * 2.471 end
        g_i18n.getAreaUnit = function() return "ac" end
        area = StorageMonitor.formatArea(10)
        showScreen("fields")
        withered = rowBy("Field 3  Wheat").sub
    """)
    check(lua.eval("area") == "24.7 ac" and lua.eval("withered") == "4.9 ac", "FIELD-011 the area in the game's unit as the middle text")


def test_field_panel_and_notes():
    lua = rt(HELPERS, """
        showScreen("fields")
        cells = {fields = T("Fields") ~= nil and T("3") ~= nil, area = T("17.0 ha") ~= nil, worth = T("--") ~= nil}
        work = isColor(T("Need work"), C("text"))
        heads = T("FIELD") ~= nil and T("NEEDS") ~= nil and T("STATE") ~= nil
        dry2 = T("Dry for 2 h") weather.getNextWeatherType = function() return 1 end
        refresh() dryDay = T("Dry for a day or more")
        weather.getNextWeatherType = function(self, t, d) if t >= 23 * 3600000 then return 3 end return 1 end
        refresh() dry8 = T("Dry for 8 h")
        weather.getIsRaining = function() return true end
        refresh() raining = T("Raining now")
    """)
    g = lua.globals()
    check(all(g.cells.values()) and g.heads, "FIELD-020 the cells Fields, Area, Harvest worth (--) and the heads")
    check(lua.eval("isColor(dry2, C('warn'))") and lua.eval("isColor(dryDay, C('ok'))") and lua.eval("isColor(dry8, C('ok'))")
          and lua.eval("isColor(raining, C('input'))"), "FIELD-021 the harvest window note and its colors")
    lua = rt(HELPERS, """
        showScreen("fields")
        toSowZero = isColor(T("To sow"), C("text"))
        local function colorOfCell(title)
            for i, d in ipairs(drawn) do if d.text == title then return drawn[i + 1] end end
        end
        sow, work, withered = colorOfCell("To sow"), colorOfCell("Need work"), colorOfCell("Withered")
    """)
    check(lua.eval("isColor(sow, C('dim'))") and lua.eval("isColor(work, C('warn'))") and lua.eval("isColor(withered, C('full'))"),
          "FIELD-020 To sow dim at 0, Need work amber and Withered red when any")


def test_field_alerts_many():
    lua = rt(HELPERS, """
        for i = 1, 4 do
            local id = 20 + i
            local f = {farmland = {id = id, owner = 1}, areaHa = 1, fieldState = {limeLevel = 1, plowLevel = 1, sprayLevel = 2, rollerLevel = 0, weedState = 0}}
            function f:getCenterOfFieldWorldPosition() return 1200, 0 end
            function f:getId() return id end
            table.insert(fields, f)
        end
        weather.getNextWeatherType = function() return 1 end
        showScreen("fields")
        ids = alertIds()
        many = spec.alertList[1].text
    """)
    check(lua.eval("ids") == "readyMany,withered_3" and lua.eval("many") == "5 fields ready to harvest",
          "FIELD-022 more than three fields ready: one alert; no rain: no rain alert (%s)" % lua.eval("ids"))


def test_field_alert_rain():
    lua = rt(HELPERS, """
        function rainText()
            for _, a in ipairs(spec.alertList) do if a.key == "harvestRain" then return a.text end end
        end
        showScreen("fields")
        one = rainText()
        local f = {farmland = {id = 21, owner = 1}, areaHa = 1, fieldState = {limeLevel = 1, plowLevel = 1, sprayLevel = 2, rollerLevel = 0, weedState = 0}}
        function f:getCenterOfFieldWorldPosition() return 1200, 0 end
        function f:getId() return 21 end
        table.insert(fields, f)
        refresh()
        two = rainText()
    """)
    check(lua.eval("one") == "1 field ready, rain in 2 h" and lua.eval("two") == "2 fields ready, rain in 2 h",
          "FIELD-022 the rain alert in the singular for one field: %s / %s" % (lua.eval("one"), lua.eval("two")))


def test_field_map():
    lua = rt(R.V14, HELPERS, """
        showScreen("fieldMap")
        map = spec.snapshot.panel.map
        labels = {}
        for _, l in ipairs(map.labels) do labels[l.id] = true end
        legend = T("Harvest") ~= nil and T("Prepare") ~= nil and T("Growing") ~= nil and T("Withered") ~= nil and T("To sow") ~= nil
        -- the runs are in their field's color: field 12 ready (green)
        local green = 0
        for _, b in ipairs(barList()) do if isColor(b, C("ok")) and b.v0 > 0.45 and b.v0 < 0.86 then green = green + 1 end end
        greenRuns = green
        top = T("READY TO HARVEST") ~= nil
        same = StorageMonitor.readFieldMap(1, nil) == map
        fields[3].farmland.owner = 2
        changed = StorageMonitor.readFieldMap(1, nil) ~= map
        fields[3].farmland.owner = 1
        fields[3].areaHa = 0.003
        StorageMonitor.mapCache = nil
        small = StorageMonitor.readFieldMap(1, nil)
        smallCells, smallLabel = 0, false
        local cell = (StorageMonitor.MAP_AREA[3] - StorageMonitor.MAP_AREA[1]) / StorageMonitor.MAP_COLS
        for _, r in ipairs(small.runs) do if r[5] == "3" then smallCells = smallCells + math.floor((r[3] - r[1] + cell * 0.12) / cell + 0.5) end end
        for _, l in ipairs(small.labels) do if l.id == "3" then smallLabel = true end end
        maxCols = 0
        for _, r in ipairs(map.runs) do maxCols = math.max(maxCols, r[3]) end
    """)
    g = lua.globals()
    check(g.labels["12"] and g.labels["7"] and g.legend and g.greenRuns > 0, "FIELD-031 colors, numbers and the legend")
    check(0 < g.smallCells < 4 and not g.smallLabel, "FIELD-031 a field of fewer than 4 cells has no number (%d cells)" % g.smallCells)
    check(g.same and g.changed and g.top, "FIELD-032 the grid is kept until the farm's fields change; the top panel is My fields'")
    lua = rt(R.V14, HELPERS, """
        -- a 1440 m wide square field: 72 cells across, 20 m each
        fields = {fields[1]}
        fields[1].getDensityMapPolygon = function() return {getVerticesList = function() return {0, 0, 1440, 0, 1440, 400, 0, 400} end} end
        StorageMonitor.mapCache = nil
        map = StorageMonitor.readFieldMap(1, nil)
        rowsN = 0 cellsAcross = 0
        local area = StorageMonitor.MAP_AREA
        local cell = (area[3] - area[1]) / 72
        local r = map.runs[1]
        cellsAcross = math.floor((r[3] - r[1]) / cell + 0.5)
        for _ in ipairs(map.runs) do rowsN = rowsN + 1 end
    """)
    check(lua.eval("cellsAcross") == 72 and lua.eval("rowsN") == 20, "FIELD-030 72 cells across, the field's proportions kept (%s x %s)"
          % (lua.eval("cellsAcross"), lua.eval("rowsN")))


# ---------------------------------------------------------------------------------------------------------------
# WX
# ---------------------------------------------------------------------------------------------------------------

def test_weather_types():
    lua = rt("""
        out = {}
        for _, n in ipairs({"SUN", "CLOUDY", "RAIN", "SNOW", "FOG", "HAIL", "TWISTER", "STORM", "THUNDER", "DUSTSTORM"}) do
            local i = StorageMonitor.weatherInfo(n)
            table.insert(out, i.title .. ":" .. i.color)
        end
        g_weatherTypeManager = {getWeatherTypeByIndex = function(self, i) return i == 5 and {name = "fog"} or nil end}
        byManager = StorageMonitor.weatherInfo(5).title
        byTable = StorageMonitor.weatherInfo(3).title
        byName = StorageMonitor.weatherInfo({name = "snow"}).title
    """)
    out = list(lua.eval("out").values())
    check(out == ["Sunny:warn", "Cloudy:dim", "Rain:input", "Snow:text", "Fog:dim", "Hail:full", "Storm:full", "Storm:full", "Storm:full",
                  "Duststorm:text"], "WX-001 the weather types' names and colors: %s" % out)
    check(lua.eval("byManager") == "Fog" and lua.eval("byTable") == "Rain" and lua.eval("byName") == "Snow",
          "WX-001 a type by number from the manager, else the game's list")


def test_weather_panel():
    lua = rt(HELPERS, """
        weather.getCurrentTemperatureTrend = function() return 1 end
        g_i18n.getTemperature = function(self, c) return c * 9 / 5 + 32 end
        showScreen("weather")
        big = T("65°")
        today = T("70° / 48°")
        rising = T("Rising")
        none = isColor(T("None"), C("ok"))
        dry = isColor(T("Dry"), C("ok"))
        heads = T("WHEN") ~= nil and T("WEATHER") ~= nil and T("TEMPERATURE") ~= nil
        note = isColor(T("Sunny"), C("warn"))
        weather.getCurrentTemperatureTrend = function() return -1 end
        weather.getRainFallScale = function() return 0.5 end
        refresh()
        falling = T("Falling") ~= nil
        rain = isColor(T("Rain"), C("input"))
        wet = isColor(T("Wet"), C("warn"))
        weather.getSnowFallScale = function() return 0.5 end
        refresh() snow = isColor(T("Snow"), C("text"))
        weather.getHailFallScale = function() return 0.5 end
        refresh() hail = TV("Hail", 0.1) ~= nil
        weather.getRainFallScale, weather.getSnowFallScale, weather.getHailFallScale = nil, nil, nil
        weather.getCurrentTemperatureTrend = nil
        weather.getTimeSinceLastRain = function() return 20 end
        refresh() steady = T("Steady") ~= nil wetAfter = T("Wet") ~= nil
        weather.getNextWeatherType = function() return 1 end
        weather.getCurrentMinMaxTemperatures = nil
        weather.forecast = nil
        refresh() noChange = T("No change today") ~= nil noToday = T("--") ~= nil
    """)
    g = lua.globals()
    check(g.big is not None and g.heads and g.note, "WX-010 the temperature in the player's unit, TEMPERATURE, the weather now as the note")
    check(g.today is not None and g.rising is not None and g.none and g.dry, "WX-011 Today high / low, Rising, None falling, Dry")
    check(g.falling and g.rain and g.wet and g.snow and g.hail, "WX-011 Falling, rain, snow, hail falling now; Wet")
    check(g.steady and g.wetAfter, "WX-011 Steady; Wet less than 30 minutes after rain")
    check(g.noChange and g.noToday, "WX-010 WX-011 No change today; -- without temperatures")


def test_weather_rows_and_alerts():
    lua = rt(HELPERS, """
        showScreen("weather")
        titles = rowsOf("title")
        subs = rowsOf("sub")
        -- raining now: no dry hours, no "soon" alert
        weather.getIsRaining = function() return true end
        refresh()
        dryRaining = spec.snapshot.panel.dryFor
        rainingIds = alertIds()
        -- a storm now: an alert with its name
        weather.getIsRaining = function() return false end
        weather.getCurrentWeatherType = function() return "STORM" end
        refresh()
        stormIds = alertIds() stormText = spec.alertList[1].text
        -- rain in 4 h: no alert
        weather.getCurrentWeatherType = function() return 1 end
        weather.getNextWeatherType = function(self, t, d) if d == 4 and t >= 19 * 3600000 then return 3 end return 1 end
        refresh()
        laterIds = alertIds()
        dry4 = spec.snapshot.panel.dryFor
        -- rain in exactly 3 h: an alert
        weather.getNextWeatherType = function(self, t, d) if d == 4 and t >= 18 * 3600000 then return 3 end return 1 end
        refresh()
        in3 = alertTexts()
    """)
    g = lua.globals()
    check(list(g.titles.values()) == ["17:00", "19:00", "21:00", "00:00", "03:00", "Tomorrow", "In 2 days", "In 3 days", "In 4 days"]
          and list(g.subs.values())[:5] == ["in 2 h", "in 4 h", "in 6 h", "in 9 h", "in 12 h"],
          "WX-020 the rows: in 2, 4, 6, 9 and 12 hours, then the next days: %s" % list(g.titles.values()))
    check(g.dryRaining == 0 and g.rainingIds == "" and g.dry4 == 4, "WX-030 0 dry hours while it rains, else the first wet hour")
    check(g.stormIds == "storm" and g.stormText == "Storm", "WX-031 a storm now is an alert with its name")
    check(g.laterIds == "" and g.in3 == "Rain in 3 h", "WX-031 rain in 3 hours is an alert, more than 3 hours ahead is not: %s" % g.in3)


# ---------------------------------------------------------------------------------------------------------------
# FLEET
# ---------------------------------------------------------------------------------------------------------------

FLEET = r"""
local function v(id, name, extra)
    local x = {id = id, typeName = "tractor", propertyState = 1}
    function x:getFullName() return name end
    function x:getOwnerFarmId() return 1 end
    function x:getIsControlled() return false end
    for k, val in pairs(extra or {}) do x[k] = val end
    return x
end
local hidden = v(5, "Hidden") function hidden:getShowInVehiclesOverview() return false end
local driven = v(6, "Driven") function driven:getIsControlled() return true end
local engine = v(7, "Engine") function engine:getIsMotorStarted() return true end
local electric = v(8, "Electric")
function electric:getConsumerFillUnitIndex(ft) return ft == 2 and 1 or nil end
function electric:getFillUnitFillLevel() return 25 end
function electric:getFillUnitCapacity() return 100 end
FillType = {DIESEL = 1, ELECTRICCHARGE = 2, METHANE = 3}
local methane = v(9, "Methane")
function methane:getConsumerFillUnitIndex(ft) return ft == 3 and 1 or nil end
function methane:getFillUnitFillLevel() return 10 end
function methane:getFillUnitCapacity() return 100 end
local dmg2 = v(10, "Dented") function dmg2:getDamageAmount() return 0.25 end
local thirsty = v(14, "Thirsty")
function thirsty:getConsumerFillUnitIndex(ft) return ft == 1 and 1 or nil end
function thirsty:getFillUnitFillLevel() return 17 end
function thirsty:getFillUnitCapacity() return 100 end
local dmg3 = v(11, "Scratched") function dmg3:getDamageAmount() return 0.35 end
local dmg5 = v(12, "Wrecked") function dmg5:getDamageAmount() return 0.55 end
fleet = {v(1, "Horse", {spec_rideable = {}}), v(2, "Pallet", {typeName = "pallet"}), v(3, "Belt", {typeName = "conveyorBelt"}),
         v(4, "Gone", {isDeleted = true}), hidden, driven, engine, electric, methane, v(13, "Leased", {propertyState = 2}),
         dmg2, dmg3, dmg5, thirsty}
g_currentMission.vehicleSystem.vehicles = fleet
"""


def test_fleet():
    lua = rt(HELPERS, FLEET, """
        showScreen("fleet")
        titles = rowsOf("title")
        subs = rowsOf("sub")
        subColors = rowsOf("subColor")
        vals = rowsOf("value")
        valueColors = rowsOf("valueColor")
        swatches = rowsOf("swatch")
        p = spec.snapshot.panel
        counts = {p.count, p.inUse, p.lowFuel, p.repair, p.leased, p.helpers}
        label = T("HELPERS WORKING") ~= nil
        bigDim = isColor(T("0"), C("dim"))
        heads = T("VEHICLE") ~= nil and T("STATUS") ~= nil and T("FUEL") ~= nil
    """)
    g = lua.globals()
    titles = list(g.titles.values())
    check(sorted(titles) == sorted(["Driven", "Engine", "Electric", "Methane", "Leased", "Dented", "Scratched", "Wrecked", "Thirsty"]),
          "FLEET-001 no horses, pallets, belts, deleted or hidden vehicles; leased ones too: %s" % titles)
    r = dict(zip(titles, zip(g.subs.values(), g.subColors.values(), g.vals.values(), g.valueColors.values(), g.swatches.values())))
    check(r["Driven"][0] == "In use" and r["Driven"][4] == "ok" and r["Engine"][0] == "Engine on" and r["Engine"][4] == "ok"
          and r["Leased"][0] == "Parked" and r["Leased"][4] == "dim", "FLEET-010 In use, Engine on (green), Parked (dim)")
    check(r["Electric"][2] == "25%" and r["Electric"][3] == "warn" and r["Methane"][2] == "10%" and r["Methane"][3] == "full"
          and r["Driven"][2] == "--" and r["Driven"][3] == "dim" and r["Thirsty"][2] == "17%" and r["Thirsty"][3] == "warn",
          "FLEET-011 battery, methane, amber under 30 %, red under 15 % (17 % is amber), -- without")
    check(r["Dented"][0] == "Parked, damage 25%" and r["Dented"][1] == "dim" and r["Scratched"][1] == "warn" and r["Wrecked"][1] == "full"
          and r["Driven"][0] == "In use", "FLEET-012 damage from 20 %: amber from 30 %, red from 50 %")
    check(titles[:2] == ["Methane", "Wrecked"] and titles[2:4] == ["Driven", "Engine"],
          "FLEET-013 low fuel and 50 %% damaged first, then in use or engine on, then parked: %s" % titles)
    c = list(g.counts.values())
    check(c == [9, 1, 1, 2, 1, 0] and g.label and g.bigDim and g.heads,
          "FLEET-020 Vehicles, In use, Low fuel, Need repair, Leased; helpers big (dim when none): %s" % c)
    lua = rt(HELPERS, """
        showScreen("fleet")
        helpersBig = isColor(T("1"), C("accent"))
        lowRed, repairAmber = nil, nil
        for i, d in ipairs(drawn) do
            if d.text == "Low fuel" then lowRed = isColor(drawn[i + 1], C("full")) end
            if d.text == "Need repair" then repairAmber = isColor(drawn[i + 1], C("warn")) end
        end
        alerts = alertTexts()
    """)
    check(lua.eval("helpersBig") and lua.eval("lowRed") and lua.eval("repairAmber"),
          "FLEET-020 helpers big in accent, Low fuel red and Need repair amber when any")
    check(lua.eval("alerts") == "Fendt 942: fuel 5%|Case Magnum: damage 75%", "FLEET-021 the alerts' texts: %s" % lua.eval("alerts"))


# ---------------------------------------------------------------------------------------------------------------
# CONTR
# ---------------------------------------------------------------------------------------------------------------

def test_my_contracts():
    lua = rt(HELPERS, """
        MissionStatus.RUNNING = 2
        local function mission(title, completion, reward, extra)
            local x = {status = 2}
            function x:getTitle() return title end
            function x:getCompletion() return completion end
            function x:getReward() return reward end
            for k, v in pairs(extra or {}) do x[k] = v end
            return x
        end
        local field = {fieldId = 31}
        local timedOut = mission("Late", 0.5, 100) function timedOut:isTimedOut() return true end
        fillTypes[100].hudOverlayFilename = "hud_wheat.png"
        g_missionManager.getMissionsByFarmId = function() return {mission("Mowing", 0.505, 1000, {field = field}),
            mission("Harvest", 0.899, 2000, {fillTypeIndex = 100}), mission("Plowing", 0.95, 3000), timedOut} end
        showScreen("contracts")
        titles = rowsOf("title")
        mowing = rowBy("Mowing")
        harvest = rowBy("Harvest")
        plowing = rowBy("Plowing")
        p = spec.snapshot.panel
        cells = T("Reward") ~= nil and T("$6,000") ~= nil and T("Almost done") ~= nil and T("Average") ~= nil and T("78%") ~= nil
        heads = T("CONTRACT") ~= nil and T("WHERE  REWARD") ~= nil and T("DONE") ~= nil
        label = T("CONTRACTS RUNNING") ~= nil and isColor(T("3"), C("accent"))
    """)
    g = lua.globals()
    check(list(g.titles.values()) == ["Plowing", "Harvest", "Mowing"], "CONTR-002 the most complete first; a timed out one left out")
    check(g.mowing.sub == "Field 31  $1,000" and g.mowing.value == "50%" and g.harvest.value == "89%",
          "CONTR-001 Field <n> without a location; the completion rounded down")
    check(g.harvest.valueColor == "text" and g.harvest.ratioColor == "accent" and g.plowing.valueColor == "ok" and g.plowing.ratioColor == "ok"
          and g.harvest.icon == "hud_wheat.png", "CONTR-001 green from 90 %, else text and accent; the crop's icon")
    check(g.cells and g.heads and g.label and g.p.almostDone == 1, "CONTR-003 the top panel: running, reward, almost done, average, heads")


def test_contracts_to_take():
    lua = rt(R.V14, HELPERS, """
        g_missionManager.hasFarmReachedMissionLimit = function() return true end
        local f = {areaHa = 4} function f:getId() return 15 end
        local function open(title, reward, field)
            local x = {status = 0, field = field}
            function x:getTitle() return title end
            function x:getReward() return reward end
            return x
        end
        local taken = open("Taken", 1, nil) taken.farmId = 2
        g_missionManager.missions = {open("Sowing", 20000, ({areaHa = 10, getId = function() return 14 end})),
            open("Spraying", 12000, f), open("Transport", 9000, nil), open("Delivery", 15000, nil), taken}
        showScreen("openContracts")
        titles = rowsOf("title")
        sowing = rowBy("Sowing")
        transport = rowBy("Transport")
        note = isColor(TP("Your farm is at"), C("warn"))
        cells = T("Best reward") ~= nil and T("$20,000") ~= nil and T("Best per ha") ~= nil and T("$3,000") ~= nil
            and T("1/3") ~= nil and T("All rewards") ~= nil and T("$56,000") ~= nil
    """)
    g = lua.globals()
    check(list(g.titles.values()) == ["Spraying", "Sowing", "Delivery", "Transport"],
          "CONTR-011 the best per hectare first, then the biggest rewards: %s" % list(g.titles.values()))
    check(g.sowing.value == "$2,000/ha" and g.sowing.sub == "Field 14  10.0 ha  $20,000" and g.transport.value == "$9,000",
          "CONTR-010 per hectare with field, area and reward; else the reward")
    check(g.note and g.cells, "CONTR-012 the top panel and the note at the limit")


# ---------------------------------------------------------------------------------------------------------------
# PROD
# ---------------------------------------------------------------------------------------------------------------

PRODS = r"""
addFillType(170, "MILK", "Milk") addFillType(171, "CHEESE", "Cheese") addFillType(172, "LETTUCE", "Lettuce") addFillType(173, "WATER", "Water")
local function prod(name, x, lines, active, levels, caps, ins, outs, extra)
    local p = {rootNode = newNode(x, 0, 0), name = name}
    function p:getName() return self.name end
    function p:getOwnerFarmId() return 1 end
    local pp = {storage = makeStorage(levels, nil, caps, x, 0), productions = lines, activeProductions = active,
        inputFillTypeIds = ins, outputFillTypeIds = outs}
    for k, v in pairs(extra or {}) do pp[k] = v end
    p.spec_productionPoint = {productionPoint = pp}
    table.insert(g_currentMission.placeableSystem.placeables, p)
    return p
end
local l1 = {id = "c", name = "Cheese", status = 3}
dairy = prod("Dairy", 450, {l1}, {l1}, {[170] = 100, [171] = 1000}, {[170] = 1000, [171] = 1000}, {[170] = true}, {[171] = true})
local l2 = {id = "l", name = "Lettuce", status = 1}
greenhouse = prod("Greenhouse", 460, {l2}, {l2}, {[173] = 100, [172] = 1}, {[173] = 1000, [172] = 1000}, {[173] = true}, {[172] = true})
greenhouse.spec_greenhouse = {hasWater = false}
local l3 = {id = "r", name = "Run", status = 1}
local l4 = {id = "o", name = "Other", status = 1}
mill = prod("Mill", 470, {l3, l4}, {l3, l4}, {[100] = 500, [101] = 0}, {[100] = 1000, [101] = 1000}, {[100] = true}, {[101] = true},
    {primaryProductFillType = 101})
local l5 = {id = "x", name = "Idle", status = 0}
shed = prod("Old Shed", 480, {l5}, {}, {[100] = 500}, {[100] = 1000}, {[100] = true}, {[172] = true, [171] = true})
local l6 = {id = "h", name = "Half", status = 1}
local l7 = {id = "h2", name = "Halt", status = 0}
half = prod("Half Plant", 490, {l6, l7}, {l6}, {[100] = 500}, {[100] = 1000}, {[100] = true}, {[171] = true})
fillTypes[101].hudOverlayFilename = "hud_chaff.png"
fillTypes[171].hudOverlayFilename = "hud_cheese.png"
"""


def test_all_productions():
    lua = rt(HELPERS, PRODS, """
        showScreen("allProductions")
        titles = rowsOf("title")
        subs = rowsOf("sub")
        swatches = rowsOf("swatch")
        icons = rowsOf("icon")
        ids = alertTexts()
        p = spec.snapshot.panel
        counts = {p.count, p.lines, p.running, p.missing, p.full, p.noWater, p.idle}
        bigWarn = isColor(T("4/8"), C("warn"))
        heads = T("PRODUCTION") ~= nil and T("STATUS") ~= nil and T("LINES") ~= nil
    """)
    g = lua.globals()
    r = dict(zip(g.titles.values(), zip(g.subs.values(), g.swatches.values(), g.icons.values())))
    check(r["Greenhouse"][0] == "No water" and r["Dairy"][0] == "Output full" and r["Mill"][0] == "Running" and r["Old Shed"][0] == "Off"
          and r["Mill Bakery"][0] == "Missing: Flour", "PROD-001 the statuses: %s" % {k: v[0] for k, v in r.items()})
    check(list(g.titles.values())[:3] == ["Dairy", "Greenhouse", "Mill Bakery"] and list(g.titles.values())[-1] == "Old Shed",
          "PROD-002 red statuses first, then running, then the others: %s" % list(g.titles.values()))
    check(r["Mill"][1] == "ok" and r["Half Plant"][1] == "warn" and r["Dairy"][1] == "full" and r["Old Shed"][1] == "dim",
          "PROD-002 green when all run, amber when some, red, dim")
    check(g.ids == "Dairy: Output full|Greenhouse: No water|Mill Bakery: Missing: Flour" or sorted(g.ids.split("|")) ==
          sorted(["Dairy: Output full", "Greenhouse: No water", "Mill Bakery: Missing: Flour"]), "PROD-002 red ones are alerts: %s" % g.ids)
    check(r["Mill"][2] == "hud_chaff.png" and r["Old Shed"][2] == "hud_cheese.png", "PROD-003 the main product's icon, else the first output")
    # the farm's 7 productions (the world's bakery has no lines): 8 lines, 4 running; idle: no line running
    check(list(g.counts.values()) == [7, 8, 4, 1, 1, 1, 4] and g.bigWarn and g.heads,
          "PROD-004 the top panel: %s" % list(g.counts.values()))
    lua = rt(HELPERS, """
        local pp = bakery.spec_productionPoint.productionPoint
        pp.storage.fillLevels[150] = 100
        showScreen("allProductions")
        plain = rowBy("Mill Bakery").sub
        noneRed = isColor(T("0/1"), C("full"))
    """)
    check(lua.eval("plain") == "Missing inputs" and lua.eval("noneRed"), "PROD-001 PROD-004 Missing inputs without an empty input; none running is red")


def test_needs_capacity_and_share():
    lua = rt(HELPERS, """
        addFillType(152, "WATER", "Water")
        g_currentMission.environment.timeAdjustment = 2
        local pp = bakery.spec_productionPoint.productionPoint
        local a = {id = "a", name = "A", status = 1, cyclesPerMinute = 1, inputs = {{fillType = 152, amount = 10}}}
        local b = {id = "b", name = "B", status = 1, cyclesPerHour = 60, inputs = {{fillTypeIndex = 152, amount = 10}}}
        pp.productions, pp.activeProductions = {a, b}, {a, b}
        pp.inputFillTypeIds = {[152] = true}
        pp.storage.fillLevels[152] = 6000
        pp.storage.capacities[152] = nil
        pp.storage.capacity = 9000
        showScreen("prodNeeds")
        water = rowBy("Mill Bakery: Water")
        pp.sharedThroughputCapacity = false
        refresh()
        water2 = rowBy("Mill Bakery: Water")
        function pp.storage:getCapacity(ft) return 12000 end
        refresh()
        water3 = rowBy("Mill Bakery: Water")
    """)
    g = lua.globals()
    check(g.water.sub == "Enough, lasts 5.0 h" and g.water2.sub == "Low, lasts 2.5 h",
          "PROD-011 shared between the lines, per minute x 60, times the time scale: %s / %s" % (g.water.sub, g.water2.sub))
    check(g.water.value == "3000 l" and g.water3.value == "6000 l", "PROD-012 the room: the storage's capacity, else its capacity")


def test_needs_low_boundary():
    lua = rt(HELPERS, """
        addFillType(152, "WATER", "Water")
        local pp = bakery.spec_productionPoint.productionPoint
        pp.inputFillTypeIds = {[152] = true}
        pp.storage.fillLevels[152] = 280
        pp.storage.capacities[152] = 1000
        pp.productions[1].cyclesPerHour = 1
        pp.productions[1].inputs = {{type = 152, amount = 1}}
        showScreen("prodNeeds")
        at28 = rowBy("Mill Bakery: Water").sub
        pp.storage.fillLevels[152] = 240
        refresh()
        at24 = rowBy("Mill Bakery: Water").sub
    """)
    check(lua.eval("at28").startswith("Enough") and lua.eval("at24").startswith("Low"),
          "PROD-010 low under 25 %% of its room: %s / %s" % (lua.eval("at28"), lua.eval("at24")))


def test_profit():
    lua = rt(R.V14, HELPERS, """
        local pp = bakery.spec_productionPoint.productionPoint
        local line = pp.productions[1]
        line.status = 2
        line.name = nil
        line.costsPerActiveHour = nil line.costsPerActiveMinute = 1
        -- an output nobody buys: its base price times the economy's factor
        addFillType(3, "FT3", "Type 3")
        fillTypes[3].pricePerLiter = 2
        g_currentMission.economyManager = {getPriceMultiplier = function() return 1.5 end}
        line.outputs = {{type = 2, amount = 1}, {type = 3, amount = 1}}
        local losing = {id = "l2", name = "Loser", status = 1, cyclesPerHour = 10, inputs = {{type = 2, amount = 10}}, outputs = {}}
        pp.productions[2] = losing
        pp.activeProductions[2] = losing
        showScreen("profit")
        rowsT = rowsOf("title")
        first = spec.snapshot.panel.rows[1]
        p = spec.snapshot.panel
        perDay = T("Per day") ~= nil
        note = T("Best: Type 2") ~= nil
        losingRed = nil
        for i, d in ipairs(drawn) do if d.text == "Losing money" then losingRed = isColor(drawn[i + 1], C("full")) end end
        heads = T("LINE") ~= nil and T("PER IN-GAME HOUR") ~= nil and T("PROFIT") ~= nil
        loserValue = rowBy("Mill Bakery: Loser").value
    """)
    g = lua.globals()
    # outputs: 100 x (1.00 + 2 x 1.5) = 400, inputs 100 x 2 x 0.20 = 40, upkeep 60
    check(abs(g.first.order + 300) < 1e-6 and g.first.title == "Mill Bakery: Type 2", "PROD-020 PROD-021 profit 400 - 40 - 60 = 300; named after its main product")
    check(g.first.sub == "Missing inputs, in $40  out $400  upkeep $60" and g.first.subColor == "warn",
          "PROD-022 a line missing inputs still counts, marked: %s" % g.first.sub)
    check(list(g.rowsT.values()) == ["Mill Bakery: Type 2", "Mill Bakery: Loser"] and g.loserValue == "-$100/h",
          "PROD-022 PROD-020 the most profitable first; a loss in red: %s" % g.loserValue)
    check(g.p.losing == 1 and g.p.waiting == 1 and g.perDay and g.note and g.losingRed and g.heads, "PROD-023 the top panel")
    lua = rt(HELPERS, """
        g_currentMission.economyManager = nil
        fillTypes[150].pricePerLiter = nil
        price = StorageMonitor.unitPrice(150)
    """)
    check(lua.eval("price") == 0, "PROD-021 nobody pays for it: 0")


# ---------------------------------------------------------------------------------------------------------------
# PEN
# ---------------------------------------------------------------------------------------------------------------

def test_pens():
    lua = rt(HELPERS, """
        addFillType(180, "MILK", "Milk") addFillType(181, "EGG", "Eggs") addFillType(182, "LIQUIDMANURE", "Slurry")
        barn.getConditionInfos = function() return {{title = "Water", ratio = 0.3}, {title = "Productivity", ratio = 0.9, valueText = "90 %"},
            {title = "Straw", ratio = 0.6}, {title = "Slurry tank", ratio = 0.97, invertedBar = true}} end
        barn.spec_husbandry.storage.fillLevels = {[182] = 10, [181] = 5, [180] = 7}
        sty.spec_husbandry.storage.fillLevels = {[182] = 10}
        fillTypes[180].hudOverlayFilename = "milk.png" fillTypes[181].hudOverlayFilename = "egg.png" fillTypes[182].hudOverlayFilename = "slurry.png"
        sty.getNumOfAnimals = function() return 20 end
        showScreen("allPens")
        cow = rowBy("Cow Barn")
        pig = rowBy("Pig Barn")
        alerts = alertTexts()
        p = spec.snapshot.panel
        cells = {T("Pens"), T("Places"), T("40/60") or T("50/60"), T("Low food"), T("Low water, straw"), T("Tanks full"), T("Food lasts")}
        heads = T("PEN") ~= nil and T("SUPPLIES") ~= nil
        foodWarn = isColor(T("36 h"), C("warn"))
    """)
    g = lua.globals()
    check(g.cow.sub == "Slurry tank is full  Water 30%  Food 36%  Straw 60%", "PEN-001 full tanks first, then the supplies lowest first: %s" % g.cow.sub)
    check(g.cow.value == "30/40" and g.cow.valueColor == "text" and g.pig.value == "20/20" and g.pig.valueColor == "warn",
          "PEN-001 animals/places, amber when full")
    check(g.cow.swatch == "warn" and g.cow.subColor == "full" and g.pig.swatch == "ok", "PEN-002 the lowest supply's color; red text with a full tank")
    check(g.cow.icon == "milk.png" and g.pig.icon == "slurry.png", "PEN-003 the pen's product, manure only when nothing else")
    check(g.alerts == "Cow Barn: Slurry tank is full", "PEN-011 a full tank is an alert: %s" % g.alerts)
    check(g.p.tanksFull == 1 and len([c for c in g.cells.values() if c is not None]) == 7 and g.heads and g.foodWarn,
          "PEN-010 the top panel with Tanks full and Food lasts (amber under 48 h)")


# ---------------------------------------------------------------------------------------------------------------
# PRICE
# ---------------------------------------------------------------------------------------------------------------

def test_selling_points():
    lua = rt("""
        local function station(name, owner, prices, extra)
            local st = {owningPlaceable = owner, isSellingPoint = true, acceptedFillTypes = {}}
            for ft in pairs(prices) do st.acceptedFillTypes[ft] = true end
            function st:getEffectiveFillTypePrice(ft) return prices[ft] end
            if name ~= nil then function st:getName() return name end end
            for k, v in pairs(extra or {}) do st[k] = v end
            return st
        end
        local pen = {spec_husbandry = {}} local noSell = {}
        g_currentMission.storageSystem.getUnloadingStations = function() return {
            station("Barn", pen, {[100] = 9}), station("Not selling", noSell, {[100] = 8}, {isSellingPoint = false}),
            station(nil, {getName = function() return "Harbor" end}, {[100] = 0.4, [101] = 0}),
            station("Market", {}, {[100] = 0.3})} end
        StorageMonitor.priceCache = nil
        best = StorageMonitor.bestPrice(100)
        noBuyer = StorageMonitor.bestPrice(101)
        -- read at most every 10 s
        g_currentMission.storageSystem.getUnloadingStations = function() return {station("New", {}, {[100] = 5})} end
        StorageMonitor.clock = StorageMonitor.clock + 9000
        cached = StorageMonitor.bestPrice(100).station
        StorageMonitor.clock = StorageMonitor.clock + 1000
        fresh = StorageMonitor.bestPrice(100).station
        fillTypes[100].economy = {factors = {1, 1, 1, 1.004, 1, 1, 1, 1, 1, 1, 1, 1}}
        g_currentMission.environment.currentPeriod = 3
        flat = StorageMonitor.priceTrend(100)
        fillTypes[100].economy = nil
        none = StorageMonitor.priceTrend(100)
    """)
    g = lua.globals()
    check(g.best.station == "Harbor" and abs(g.best.price - 0.4) < 1e-9, "PRICE-001 PRICE-002 not pens or stations that don't sell; the building's name")
    check(g.noBuyer is None, "PRICE-002 a price of 0 is nobody buying")
    check(g.cached == "Harbor" and g.fresh == "New", "PRICE-002 read at most every 10 seconds")
    check(abs(g.flat - 0.4) < 1e-6 and g.none is None, "PRICE-003 a trend under 0.5 %, none without a curve")
    lua = rt("""
        m = newMonitor(false)
        local st = {owningPlaceable = {getName = function() return "Mill" end}, isSellingPoint = true, acceptedFillTypes = {[100] = true}}
        function st:getEffectiveFillTypePrice(ft) return 0.5 end
        g_currentMission.storageSystem.getUnloadingStations = function() return {st} end
        fillTypes[100].economy = {factors = {1, 1, 1, 1.002, 1, 1, 1, 1, 1, 1, 1, 1}}
        g_currentMission.environment.currentPeriod = 3
        set(m, "mode", 2) m:rescanStorageMonitor() frame()
        zero = isColor(T("0%"), C("dim"))
        nobody = isColor(T("nobody buys it"), C("dim"))
        dashes = T("--") ~= nil
        station = isColor(T("Mill"), C("accent"))
        heads = T("PRODUCT") ~= nil and T("BEST PRICE AT") ~= nil and T("PER 1000 L") ~= nil and T("TREND") ~= nil and T("VALUE") ~= nil
        order = {}
        for _, it in ipairs(m.spec_storageMonitor.snapshot.items) do table.insert(order, it.title) end
    """)
    g = lua.globals()
    check(g.zero and g.nobody and g.dashes and g.station and g.heads, "PRICE-003 PRICE-012 0% dim, nobody buys it, --, the station in accent, the heads")
    check(list(g.order.values()) == ["Wheat", "Chaff"], "PRICE-010 products nobody buys come last")


def test_price_board_columns_and_panel():
    lua = rt("""
        m = newMonitor(false)
        local st = {owningPlaceable = {getName = function() return "Mill" end}, isSellingPoint = true, acceptedFillTypes = {}}
        for i = 1, 30 do st.acceptedFillTypes[i] = true sNear.fillLevels[i] = 1000 + i end
        st.acceptedFillTypes[100], st.acceptedFillTypes[101] = true, true
        function st:getEffectiveFillTypePrice(ft) return 0.1 end
        g_currentMission.storageSystem.getUnloadingStations = function() return {st} end
        set(m, "mode", 2) m:rescanStorageMonitor() frame()
        cols = m.spec_storageMonitor.layout.cols
        local n = 0
        for _, d in ipairs(drawn) do if d.text == "PER 1000 L" then n = n + 1 end end
        priceHeads = n
        noValueHead = T("VALUE") == nil
        price = T("$100") ~= nil
        fallingNote = isColor(T("0 rising  0 falling"), C("ok"))
        mostValuable = T("Wheat  $10,000") ~= nil
        market = isColor(T("Mill"), C("accent"))
        stock = isColor(T(StorageMonitor.formatMoney(m.spec_storageMonitor.snapshot.value)), C("ok"))
        -- an empty screen stays as it is
        sNear.fillLevels = {}
        StorageMonitor.refreshStorageMonitorData(m) frame()
        emptyStays = not m.spec_storageMonitor.snapshot.prices and T("Empty") ~= nil
    """)
    g = lua.globals()
    check(g.cols == 3 and g.priceHeads == 3 and g.noValueHead and g.price, "PRICE-012 in columns: product, price per 1000 l and trend")
    check(g.fallingNote and g.mostValuable and g.market and g.stock, "PRICE-011 stock value, most valuable, best market, next month")
    check(g.emptyStays, "PRICE-013 a screen without products stays as it is")
    lua = rt("""
        m = newMonitor(false)
        local st = {owningPlaceable = {getName = function() return "Mill" end}, isSellingPoint = true, acceptedFillTypes = {[100] = true, [101] = true}}
        function st:getEffectiveFillTypePrice(ft) return 0.5 end
        g_currentMission.storageSystem.getUnloadingStations = function() return {st} end
        g_currentMission.environment.currentPeriod = 3
        fillTypes[101].economy = {factors = {1, 1, 1, 0.5, 1, 1, 1, 1, 1, 1, 1, 1}}
        set(m, "mode", 2) m:rescanStorageMonitor() frame()
        amber = isColor(T("0 rising  1 falling"), C("warn"))
    """)
    check(lua.eval("amber"), "PRICE-011 NEXT MONTH amber when more fall than rise")


def test_sell_plan():
    lua = rt(R.V14, HELPERS, """
        addFillType(5, "NOCURVE", "No Curve") sNear.fillLevels[5] = 1000
        addFillType(6, "TINY", "Tiny Gain") sNear.fillLevels[6] = 1000
        fillTypes[6].economy = {factors = {1, 1, 1.0, 1.005, 1, 1, 1, 1, 1, 1, 1, 1}}
        addFillType(7, "NEXT", "Next Month") sNear.fillLevels[7] = 1000
        fillTypes[7].economy = {factors = {1, 1, 1.0, 1.5, 1, 1, 1, 1, 1, 1, 1, 1}}
        addFillType(8, "UNSOLD", "Unsold") sNear.fillLevels[8] = 1000
        local elevator = {getName = function() return "Grain Elevator" end}
        local st = {owningPlaceable = elevator, isSellingPoint = true, acceptedFillTypes = {[100] = true, [101] = true, [5] = true, [6] = true, [7] = true}}
        function st:getEffectiveFillTypePrice(ft) return ({[100] = 0.5, [101] = 0.1, [5] = 1, [6] = 2, [7] = 3})[ft] end
        g_currentMission.storageSystem.getUnloadingStations = function() return {st} end
        showScreen("sellPlan")
        titles = rowsOf("title")
        subs = rowsOf("sub")
        vals = rowsOf("value")
        p = spec.snapshot.panel
        cells = T("At the best months") ~= nil and T("More if you wait") ~= nil and T("Sell now") ~= nil and T("Better later") ~= nil
            and T("Products") ~= nil and T("STOCK VALUE") ~= nil
        heads = T("PRODUCT") ~= nil and T("BEST TIME") ~= nil and T("GAIN") ~= nil
    """)
    g = lua.globals()
    r = dict(zip(g.titles.values(), zip(g.subs.values(), g.vals.values())))
    check("Unsold" not in r and "Type 1" not in r, "PRICE-020 only products that sell somewhere")
    check(r["Tiny Gain"][0] == "Sell now: the best month" and r["Next Month"][0] == "Best next month: +50%"
          and r["Next Month"][1] == "+$1,500" and r["No Curve"][0] == "No seasonal prices" and r["No Curve"][1] == "$1,000",
          "PRICE-021 under 1 %% sell now; next month; no curve: %s" % r)
    titles = list(g.titles.values())
    # sell now: chaff (best now, 1 l), Tiny Gain ($2,000); better later: Wheat (+$70,500), Next Month (+$1,500); no curve last
    check(titles == ["Tiny Gain", "Chaff", "Wheat", "Next Month", "No Curve"],
          "PRICE-022 sell now (most valuable first), better later (biggest gain first), no curve last: %s" % titles)
    check(g.cells and g.heads and g.p.hold == 2 and g.p.sellNow == 3, "PRICE-023 the top panel (%s hold, %s sell now)" % (g.p.hold, g.p.sellNow))


def run():
    for t in (test_farm_screens_order, test_farm_screens_available, test_farm_screens_anywhere, test_boards_have_no_extras,
              test_board_sort, test_empty_boards, test_board_rows_drawn, test_board_flags, test_board_top_panel, test_board_reads,
              test_owner_farm_fallbacks, test_all_farms, test_message_sizes,
              test_crop_stages, test_field_rows, test_field_needs, test_field_panel_and_notes, test_field_alerts_many, test_field_alert_rain,
              test_field_map,
              test_weather_types, test_weather_panel, test_weather_rows_and_alerts,
              test_fleet, test_my_contracts, test_contracts_to_take,
              test_all_productions, test_needs_capacity_and_share, test_needs_low_boundary, test_profit, test_pens,
              test_selling_points, test_price_board_columns_and_panel, test_sell_plan):
        try:
            t()
        except Exception as e:
            check(False, "%s raised %s: %s" % (t.__name__, type(e).__name__, e))
