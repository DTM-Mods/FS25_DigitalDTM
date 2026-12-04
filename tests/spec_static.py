"""Spec tests of the package and the models: modDesc.xml, the placeable XMLs, the i3d files, the README table, the
texts, and how the scripts register with the game (MOD-, MODEL-). Run by tests/run_all.py."""
import os
import re
import xml.dom.minidom
import xml.etree.ElementTree as ET

import run_tests as R
from run_tests import check, ROOT

MODELS = ["kiosk", "wall", "billboard", "billboard2", "wallMount", "buildingMount", "hanging"]


def read(path):
    return open(os.path.join(ROOT, path), encoding="utf-8").read()


def en_texts():
    dom = xml.dom.minidom.parse(os.path.join(ROOT, "translations", "translation_en.xml"))
    return {t.getAttribute("name"): t.getAttribute("text") for t in dom.getElementsByTagName("text")}


def placeable(model):
    return ET.parse(os.path.join(ROOT, "placeables", "monitor_%s.xml" % model)).getroot()


def mod_desc():
    return ET.parse(os.path.join(ROOT, "modDesc.xml")).getroot()


def en_description():
    return mod_desc().find("description/en").text


# ---------------------------------------------------------------------------------------------------------------
# modDesc.xml
# ---------------------------------------------------------------------------------------------------------------

def test_mod_desc():
    md = mod_desc()
    check(md.get("descVersion") == "116" and md.findtext("title/en") == "Better Digital Display"
          and md.findtext("author") == "DTM Mods, Fennell" and md.findtext("iconFilename") == "icon_storageMonitor.dds"
          and md.find("multiplayer").get("supported") == "true",
          "MOD-001 title, author, descVersion 116, icon and multiplayer")
    sources = [s.get("filename") for s in md.findall("extraSourceFiles/sourceFile")]
    spec = md.find("placeableSpecializations/specialization")
    ptype = md.find("placeableTypes/type")
    check(sources == ["scripts/StorageMonitorSettingsEvent.lua"]
          and (spec.get("name"), spec.get("className"), spec.get("filename")) == ("storageMonitor", "StorageMonitor", "scripts/StorageMonitor.lua")
          and ptype.get("name") == "storageMonitor" and ptype.get("parent") == "simplePlaceable"
          and [s.get("name") for s in ptype.findall("specialization")] == ["storageMonitor", "infoTrigger"],
          "MOD-002 source file, specialization and placeable type: %s" % sources)
    items = [s.get("xmlFilename") for s in md.findall("storeItems/storeItem")]
    check(items == ["placeables/monitor_%s.xml" % m for m in ["kiosk", "wall", "billboard", "wallMount", "buildingMount", "hanging", "billboard2"]],
          "MOD-003 shop items in order: %s" % items)
    actions = {a.get("name"): a.get("category") for a in md.findall("actions/action")}
    keys = {b.get("action"): b.find("binding").get("input") for b in md.findall("inputBinding/actionBinding")}
    check(actions == {"STORAGE_MONITOR_PAGE_UP": "ONFOOT", "STORAGE_MONITOR_PAGE_DOWN": "ONFOOT",
                      "STORAGE_MONITOR_PREV_SCREEN": "ONFOOT", "STORAGE_MONITOR_NEXT_SCREEN": "ONFOOT"}
          and keys == {"STORAGE_MONITOR_PAGE_UP": "KEY_pageup", "STORAGE_MONITOR_PAGE_DOWN": "KEY_pagedown",
                       "STORAGE_MONITOR_PREV_SCREEN": "KEY_home", "STORAGE_MONITOR_NEXT_SCREEN": "KEY_end"}
          and all(b.find("binding").get("device") == "KB_MOUSE_DEFAULT" for b in md.findall("inputBinding/actionBinding")),
          "MOD-004 four on-foot actions with keyboard defaults: %s %s" % (actions, keys))

    # the English description lists every model with the price and upkeep of its XML
    desc = en_description()
    en = en_texts()
    found = 0
    for model in MODELS:
        x = placeable(model)
        name = en["shopItem_storageMonitor_%s" % model]
        m = re.search(re.escape(name) + r"\nCategory: Buildings > Tools\nPrice: \$([\d,]+)\nMonthly upkeep: \$(\d+)", desc)
        ok = m is not None and int(m.group(1).replace(",", "")) == int(x.findtext("storeData/price")) \
            and int(m.group(2)) == int(x.findtext("storeData/dailyUpkeep"))
        check(ok, "MOD-005 the English description lists %s with its XML price and upkeep" % name)
        found += ok
    check(found == 7, "MOD-005 all seven models in the English description (%d)" % found)


def test_desc_numbers():
    """MOD-006: the numbers in the English description are the code's."""
    lua = R.new_runtime()
    SM = lua.globals().StorageMonitor
    desc = en_description()
    widths = list(SM.SIZE_WIDTHS.values())
    heights = list(SM.HEIGHTS.values())
    m = re.search(r"screen size \(([\d.]+) to ([\d.]+) m wide\)", desc)
    check(m is not None and float(m.group(1)) == widths[0] and float(m.group(2)) == widths[-1],
          "MOD-006 screen size %s matches SIZE_WIDTHS %s..%s" % (m and m.groups(), widths[0], widths[-1]))
    m = re.search(r"Hanging: ([\d.]+) to ([\d.]+) m\)", desc)
    check(m is not None and float(m.group(1)) == heights[0] and float(m.group(2)) == heights[-1],
          "MOD-006 height %s matches HEIGHTS" % (m and m.groups(),))
    m = re.search(r"brightness \((\d+) levels", desc)
    check(m is not None and int(m.group(1)) == len(SM.BRIGHTNESS), "MOD-006 brightness levels")
    m = re.search(r"up to (\d+), in up to (\d+) columns", desc)
    n, cols = int(m.group(1)), int(m.group(2))
    check(SM.computeListLayout(n).pages == 1 and SM.computeListLayout(n + 1).pages > 1
          and SM.computeListLayout(n).cols == cols and len(SM.LIST_FIT) == cols,
          "MOD-006 up to %d products in up to %d columns on one page" % (n, cols))
    m = re.search(r"\((\d+) to (\d+) seconds each\)", desc)
    times = [t for t in SM.SLIDE_TIMES.values() if t > 0]
    check(m is not None and int(m.group(1)) * 1000 == min(times) and int(m.group(2)) * 1000 == max(times),
          "MOD-006 slideshow %s s matches SLIDE_TIMES" % (m and m.groups(),))


# ---------------------------------------------------------------------------------------------------------------
# loading: what the scripts register
# ---------------------------------------------------------------------------------------------------------------

PRE = r"""
eventClasses = {}
function InitEventClass(class, name) table.insert(eventClasses, name) end
listenersOf = {}
functionsOf = {}
overwritten = {}
SpecializationUtil = {
    registerFunction = function(t, name, fn) t.functions[name] = fn table.insert(functionsOf, name) end,
    registerEventListener = function(t, name, spec) table.insert(listenersOf, name) end,
    registerOverwrittenFunction = function(t, name, fn) table.insert(overwritten, name) end,
}
InputAction = {STORAGE_MONITOR_PAGE_UP = "PU", STORAGE_MONITOR_PAGE_DOWN = "PD",
               STORAGE_MONITOR_PREV_SCREEN = "PREV", STORAGE_MONITOR_NEXT_SCREEN = "NEXT"}
registered = {}
g_inputBinding.registerActionEvent = function(self, action, target, cb, a, b, c, d, e, f)
    table.insert(registered, {action = action, cb = cb})
    return true, "ev_" .. action
end
priorities = {}
g_inputBinding.setActionEventTextPriority = function(self, id, p) priorities[id] = p end
XMLValueType = {NODE_INDEX = "node", FLOAT = "float", STRING = "string", BOOL = "bool", INT = "int"}
function newSchema()
    local s = {entries = {}}
    function s:setXMLSpecializationType() end
    function s:register(t, path, desc, default) table.insert(self.entries, {t = t, path = path, default = default}) end
    return s
end
"""


def new_runtime_pre():
    lua = R.lupa.LuaRuntime(unpack_returned_tuples=True)
    lua.execute(R.STUBS)
    lua.execute(PRE)
    for name in ("StorageMonitor.lua", "StorageMonitorSettingsEvent.lua"):
        lua.execute(read(os.path.join("scripts", name)))
    return lua


def test_loading():
    lua = new_runtime_pre()
    g = lua.globals()
    ls = list(g.listeners.values())
    check(len(ls) == 1 and ls[0].update is not None and ls[0].draw is not None,
          "MOD-010 one mod event listener with update and draw")
    check(sorted(g.eventClasses.values()) == ["StorageMonitorGraphEvent", "StorageMonitorSettingsEvent"],
          "MOD-010 the two network events: %s" % list(g.eventClasses.values()))
    lua.execute("PlayerInputComponent.registerGlobalPlayerActionEvents()")
    actions = [r.action for r in g.registered.values()]
    check(actions == ["PU", "PD", "PREV", "NEXT"],
          "MOD-010 KEY-030 the keys join the player's global action events: %s" % actions)
    # KEY-030 high text priority, hidden at the start
    check(all(g.priorities["ev_" + a] == g.GS_PRIO_HIGH for a in actions)
          and all(g.actionActive["ev_" + a] is False for a in actions),
          "KEY-030 the keys have a high text priority and start hidden")

    lua.execute("""
        StorageMonitor.registerEventListeners({functions = {}})
        StorageMonitor.registerFunctions({functions = {}})
        StorageMonitor.registerOverwrittenFunctions({functions = {}})
    """)
    check(g.StorageMonitor.prerequisitesPresent({}) is True and g.StorageMonitor.prerequisitesPresent(None) is True,
          "MOD-011 the prerequisites are always met")
    check(list(g.listenersOf.values()) == ["onLoad", "onPostFinalizePlacement", "onDelete", "onReadStream", "onWriteStream"],
          "MOD-011 event listeners: %s" % list(g.listenersOf.values()))
    check(list(g.functionsOf.values()) == ["storageMonitorTriggerCallback", "setStorageMonitorSettings", "setStorageMonitorSize",
                                           "getStorageMonitorSettings", "rescanStorageMonitor"],
          "MOD-011 functions: %s" % list(g.functionsOf.values()))
    check(list(g.overwritten.values()) == ["updateInfo"], "MOD-011 updateInfo is overwritten")

    # MOD-012 the placeable XML keys
    lua.execute("schema = newSchema() StorageMonitor.registerXMLPaths(schema, 'placeable')")
    reg = {e.path: (e.t, e.default) for e in g.schema.entries.values()}
    base = "placeable.storageMonitor"
    defaults = {base + "#width": 2.4, base + "#drawDistance": 45, base + "#searchRadius": 40,
                base + ".mount#mode": "ground", base + ".mount#bottom": 2, base + ".mount#lowerExtent": 0.85}
    check(all(k in reg and reg[k][1] == v for k, v in defaults.items()), "MOD-012 defaults: %s" % {k: reg.get(k) for k in defaults})
    nodes = ["#screenNode", "#playerTrigger", "#barTemplate", "#iconTemplate", "#glassNode", "#collisions", ".mount#node",
             ".back#screenNode", ".back#barTemplate", ".back#iconTemplate", ".back#glassNode"]
    check(all(reg.get(base + n, (None,))[0] == "node" for n in nodes) and reg.get(base + "#maxWidth", (None,))[0] == "float",
          "MOD-012 the node keys and maxWidth are registered")
    check(len(reg) == len(defaults) + len(nodes) + 1, "MOD-012 nothing else is registered (%d keys)" % len(reg))

    # MOD-013 the savegame keys
    lua.execute("Placeable = {xmlSchemaSavegame = newSchema()} StorageMonitor.initSpecialization()")
    paths = [e.path for e in g.Placeable.xmlSchemaSavegame.entries.values()]
    prefix = "placeables.placeable(?).FS25_DigitalDTM.storageMonitor"
    check(all(p.startswith(prefix) for p in paths), "MOD-013 under %s" % prefix)
    attrs = {p[len(prefix):] for p in paths}
    wanted = {"#picked", "#pickX", "#pickZ", "#connected", "#size", "#height", "#brightness", "#theme", "#title", "#mode",
              "#alerts", "#fullAt", "#priceFillType", "#pricePerThousand", "#slideTime", ".slide(?)#x", ".slide(?)#z",
              "#message", "#messageTime", ".only(?)#fillType", ".history#key", ".history.s(?)#t", ".history.s(?)#v",
              ".history.s(?)#c"}
    check(attrs == wanted, "MOD-013 the savegame keys: %s" % sorted(attrs ^ wanted))
    check(g.StorageMonitor.SAVE_KEY == "FS25_DigitalDTM.storageMonitor", "MOD-013 the key carries the mod's name")


def test_lua51_only():
    for name in ("StorageMonitor.lua", "StorageMonitorSettingsEvent.lua"):
        code = re.sub(r"--[^\n]*", "", read(os.path.join("scripts", name)))
        code = re.sub(r'"(?:[^"\\\n]|\\.)*"', '""', code)
        check(not re.search(r"\b(pcall|xpcall|goto)\b", code) and "//" not in code,
              "MOD-014 %s: no pcall, xpcall, goto or //" % name)
    # and it really is Lua 5.1: the scripts load in a Lua 5.1 runtime
    lua = R.new_runtime()
    check(lua.eval("_VERSION") == "Lua 5.1", "MOD-014 the tests run the scripts on Lua 5.1 (%s)" % lua.eval("_VERSION"))


def test_texts():
    # MOD-021 the texts built from a state are in the files too
    trans = {lang: read("translations/translation_%s.xml" % lang) for lang in ("en", "de", "fr")}
    built = ["storageMonitor_line_%s" % s for s in ("running", "missing", "full", "off")] + \
            ["storageMonitor_bunker_%s" % s for s in ("filling", "fermenting", "ready")] + \
            ["storageMonitor_fullIn", "storageMonitor_emptyIn"]
    for lang, t in trans.items():
        missing = [k for k in built if 'name="%s"' % k not in t]
        check(not missing, "MOD-021 %s has the texts built from a state: %s" % (lang, missing))

    # MOD-022 getText: the game's text, else the script's English, else the key
    lua = R.new_runtime()
    lua.execute("""
        g_i18n.hasText = function(self, k) return k == "known" end
        g_i18n.getText = function(self, k) return "TRANSLATED" end
        a = StorageMonitor.getText("known", "fallback")
        b = StorageMonitor.getText("unknown", "fallback")
        c = StorageMonitor.getText("unknown")
    """)
    g = lua.globals()
    check((g.a, g.b, g.c) == ("TRANSLATED", "fallback", "unknown"), "MOD-022 getText order: %s" % [g.a, g.b, g.c])

    # MOD-022 the script's English equals translation_en.xml
    src = read("scripts/StorageMonitor.lua")
    en = en_texts()
    q = r'"((?:[^"\\]|\\.)*)"'
    pairs = set()
    for pattern in (r'(?:getText|\bT)\("([A-Za-z0-9_]+)",\s*' + q, r'key = "([A-Za-z0-9_]+)",\s*fallback = ' + q,
                    r'\{"(storageMonitor_[A-Za-z0-9_]+)", ' + q):
        pairs |= set(re.findall(pattern, src))
    for state, text_ in (("running", "Running"), ("missing", "Missing inputs"), ("full", "Output full"), ("off", "Off")):
        check(('%s = "%s"' % (state, text_)) in src, "MOD-022 LINE_TEXTS has %s" % state)
        pairs.add(("storageMonitor_line_" + state, text_))
    for state, text_ in (("filling", "Filling"), ("fermenting", "Fermenting"), ("ready", "Ready")):
        pairs.add(("storageMonitor_bunker_" + state, text_))
    differ = sorted({k for k, v in pairs if en.get(k) != v.replace('\\"', '"')})
    check(differ == [], "MOD-022 the script's English equals translation_en.xml for every text: %s differ" % differ)
    check(len(pairs) > 300, "MOD-022 the comparison saw the script's texts (%d)" % len(pairs))


def test_texts_used():
    # MOD-023 every text of the translation files is used somewhere
    keys = set(en_texts())
    used = set()
    sources = [read(os.path.join("scripts", n)) for n in os.listdir(os.path.join(ROOT, "scripts")) if n.endswith(".lua")]
    sources += [read(os.path.join("placeables", n)) for n in os.listdir(os.path.join(ROOT, "placeables")) if n.endswith(".xml")]
    sources.append(read("modDesc.xml"))
    for src in sources:
        used |= {k for k in keys if re.search(r'["$_]' + re.escape(k) + r'["<\s]', src) or ('"%s"' % k) in src}
    # the texts built from a state, and an action's input_ text
    lua = R.new_runtime()
    for table_, prefix in (("LINE_TEXTS", "storageMonitor_line_"), ("BUNKER_TEXTS", "storageMonitor_bunker_")):
        used |= {prefix + s for s in lua.eval("StorageMonitor.%s" % table_).keys()}
    used |= {"input_" + a.get("name") for a in mod_desc().findall("actions/action")}
    unused = sorted(keys - used)
    check(unused == [], "MOD-023 every text of the translation files is used: %s unused" % unused)
    check(len(keys & used) > 300, "MOD-023 the check saw the texts (%d)" % len(keys & used))


# ---------------------------------------------------------------------------------------------------------------
# the models
# ---------------------------------------------------------------------------------------------------------------

SHOP = {"kiosk": ("Kiosk", 3500, 2), "wall": ("Wall", 6500, 3), "billboard": ("Billboard", 12000, 5),
        "billboard2": ("Two-Sided Billboard", 18000, 7), "wallMount": ("Silo Mount", 6000, 3),
        "buildingMount": ("Wall Mount", 5500, 3), "hanging": ("Hanging", 5500, 3)}
SCREEN = {"kiosk": (1.2, 3, 30), "wall": (2.4, 6, 50), "billboard": (4, 12, 90), "billboard2": (4, 12, 90),
          "wallMount": (2.4, 12, 50), "buildingMount": (2.4, 12, 50), "hanging": (2.4, 12, 50)}


def i3d_tree(model):
    root = ET.parse(os.path.join(ROOT, "i3d", "monitor_%s.i3d" % model)).getroot()
    return root


def node_children(el):
    return [c for c in el if c.tag in ("TransformGroup", "Shape", "Light", "Camera", "Dynamic")]


def resolve(root, path):
    comp, _, rest = path.partition(">")
    node = node_children(root.find("Scene"))[int(comp)]
    for part in rest.split("|") if rest else []:
        node = node_children(node)[int(part)]
    return node


def test_models():
    en = en_texts()
    for model in MODELS:
        x = placeable(model)
        sd = x.find("storeData")
        name, price, upkeep = SHOP[model]
        key = sd.findtext("name")
        check(key == "$l10n_shopItem_storageMonitor_%s" % model and en[key[6:]] == "Better Digital Display (%s)" % name,
              "MODEL-001 %s is %s" % (model, en.get(key[6:])))
        check(int(sd.findtext("price")) == price and int(sd.findtext("dailyUpkeep")) == upkeep,
              "MODEL-002 %s price %s / upkeep %s" % (model, sd.findtext("price"), sd.findtext("dailyUpkeep")))
        place = x.find("placement")
        check(sd.findtext("lifetime") == "1000" and sd.findtext("brand") == "NONE" and sd.findtext("category") == "placeableMisc"
              and sd.findtext("functions/function") == "$l10n_function_storageMonitor"
              and sd.findtext("image") == "store/store_%s.png" % model
              and (sd.findtext("brush/type"), sd.findtext("brush/category"), sd.findtext("brush/tab")) == ("placeable", "buildings", "tools")
              and x.findtext("base/canBeRenamed") == "false" and x.findtext("base/boughtWithFarmland") == "true"
              and place.get("useRandomYRotation") == "false" and place.get("useManualYRotation") == "true"
              and x.find("leveling").get("requireLeveling") == "false" and x.find("infoTrigger").get("triggerNode") == "infoTrigger"
              and x.get("type") == "storageMonitor",
              "MODEL-003 %s store data, base, placement and info trigger" % model)
        check(os.path.exists(os.path.join(ROOT, "store", "store_%s.dds" % model)), "MODEL-003 %s shop image ships as .dds" % model)
        sm = x.find("storageMonitor")
        width, maxw, dist = SCREEN[model]
        check(float(sm.get("width")) == width and float(sm.get("maxWidth")) == maxw and float(sm.get("drawDistance")) == dist
              and float(sm.get("searchRadius")) == 40,
              "MODEL-010 %s width %s, max %s, reading distance %s, search radius %s" % (model, sm.get("width"), sm.get("maxWidth"), sm.get("drawDistance"), sm.get("searchRadius")))
        mount = sm.find("mount")
        if model in ("wallMount", "buildingMount", "hanging"):
            ok = mount.get("mode") == "silo" and float(mount.get("bottom")) == (2.5 if model == "hanging" else 2.0) \
                and float(mount.get("lowerExtent")) == 0.846
        else:
            ok = mount.get("mode") == "ground"
        check(ok and mount.get("node") == "mount", "MODEL-011 %s mount %s" % (model, mount.attrib))
        back = sm.find("back")
        check((back is not None) == (model == "billboard2"), "MODEL-012 only the two-sided billboard has a back screen (%s)" % model)
        if back is not None:
            check(back.attrib == {"screenNode": "screenBack", "barTemplate": "barTemplateBack", "iconTemplate": "iconTemplateBack",
                                  "glassNode": "screenGlassBack"}, "MODEL-012 the back screen's own nodes: %s" % back.attrib)

        # the i3d
        check(x.findtext("base/filename") == "i3d/monitor_%s.i3d" % model, "MODEL-020 %s loads its own i3d" % model)
        root = i3d_tree(model)
        maps = {m.get("id"): m.get("node") for m in x.findall("i3dMappings/i3dMapping")}
        for mid, path in maps.items():
            node = resolve(root, path)
            check(node.get("name") == mid, "MODEL-020 %s mapping %s (%s) is the node %s" % (model, mid, path, node.get("name")))
        used = {v for k, v in sm.attrib.items() if k in ("screenNode", "playerTrigger", "barTemplate", "iconTemplate", "glassNode", "collisions")}
        used |= {mount.get("node")} | (set(back.attrib.values()) if back is not None else set())
        check(used <= set(maps), "MODEL-020 %s every node the script uses is mapped: %s" % (model, sorted(used - set(maps))))
        faces = [("screen", "barTemplate", "iconTemplate", "screenGlass")]
        if back is not None:
            faces.append(("screenBack", "barTemplateBack", "iconTemplateBack", "screenGlassBack"))
        for screen, bar, ico, glass in faces:
            check(maps[bar].startswith(maps[screen] + "|") and maps[ico].startswith(maps[screen] + "|")
                  and maps[screen].startswith(maps["mount"] + "|") and maps[glass].startswith(maps["mount"] + "|"),
                  "MODEL-021 %s templates under %s, screen and glass under the mount" % (model, screen))
        coll = resolve(root, maps["collisions"])
        names = sorted(c.get("name") for c in node_children(coll))
        widths = [w for w in (0.8, 1.2, 1.6, 2.0, 2.4, 3.0, 3.6, 4.2, 4.8, 6.0, 7.2, 8.4, 9.6, 12.0) if w <= maxw + 1e-6]
        check(names == sorted("collision_%03d" % round(w * 100) for w in widths),
              "MODEL-022 %s one collision per size up to %s m: %s" % (model, maxw, names))
        mats = {m.get("materialId"): m for m in root.iter("Material")}
        files = {f.get("fileId"): f.get("filename") for f in root.iter("File")}
        glass_shape = resolve(root, maps["screenGlass"])
        gm = mats[glass_shape.get("materialIds")]
        params = {p.get("name"): p.get("value") for p in gm.iter("CustomParameter")}
        check(files[gm.get("customShaderId")] == "$data/shaders/glowShader.xml" and gm.get("customShaderVariation") == "staticLight"
              and files[gm.find("Texture").get("fileId")] == "../textures/screen_night.dds" and float(params["lightControl"]) == 0.25,
              "MODEL-023 %s glass: glowShader staticLight, night texture, lightControl 0.25" % model)
        bm = mats[resolve(root, maps["barTemplate"]).get("materialIds")]
        check(files[bm.get("customShaderId")] == "$data/shaders/glowShader.xml" and bm.get("customShaderVariation") == "staticLight"
              and any(p.get("name") == "emitColor" for p in bm.iter("CustomParameter")),
              "MODEL-023 %s bar: glowShader staticLight with an emitColor" % model)


def test_readme_table():
    readme = read("README.md")
    rows = re.findall(r"^\| ([A-Za-z -]+) \| ([\d.]+) m[^|]*\| ([\d,]+) \| (\d+) m", readme, re.M)
    table = {r[0].strip(): (float(r[1]), int(r[2].replace(",", "")), int(r[3])) for r in rows}
    check(len(table) == 7, "MODEL-013 the README table has seven models: %s" % list(table))
    for model, (name, price, _) in SHOP.items():
        x = placeable(model)
        sm = x.find("storageMonitor")
        want = (float(sm.get("width")), int(x.findtext("storeData/price")), int(float(sm.get("drawDistance"))))
        check(table.get(name) == want, "MODEL-013 README %s %s = XML %s" % (name, table.get(name), want))


def run():
    test_mod_desc()
    test_desc_numbers()
    test_loading()
    test_lua51_only()
    test_texts()
    test_texts_used()
    test_models()
    test_readme_table()
