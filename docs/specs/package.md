# Mod package (MOD)
What `modDesc.xml` declares, how the scripts register with the game when they load, and the texts in every
language. The zip is `FS25_DigitalDTM.zip`; the savegame keys carry that name.

## modDesc.xml
- **MOD-001** The mod is "Better Digital Display" by "DTM Mods, Fennell", `descVersion` 116, with the icon
  `icon_storageMonitor.dds`, and supports multiplayer.
- **MOD-002** It loads `scripts/StorageMonitorSettingsEvent.lua` as an extra source file and the placeable
  specialization `storageMonitor` (class `StorageMonitor`, `scripts/StorageMonitor.lua`), and declares the placeable
  type `storageMonitor` (parent `simplePlaceable`) with the specializations `storageMonitor` and `infoTrigger`.
- **MOD-003** The shop items are, in this order: `placeables/monitor_kiosk.xml`, `monitor_wall.xml`,
  `monitor_billboard.xml`, `monitor_wallMount.xml`, `monitor_buildingMount.xml`, `monitor_hanging.xml`,
  `monitor_billboard2.xml`.
- **MOD-004** There are four on-foot actions with keyboard defaults: `STORAGE_MONITOR_PAGE_UP` (Page Up),
  `STORAGE_MONITOR_PAGE_DOWN` (Page Down), `STORAGE_MONITOR_PREV_SCREEN` (Home) and `STORAGE_MONITOR_NEXT_SCREEN`
  (End).
- **MOD-005** The description is there in all 27 languages of the game. The English one lists, for every model, the
  price and upkeep its placeable XML has (`price`, `dailyUpkeep`).
- **MOD-006** The numbers in the English description match the code: screen size 0.8 to 12 m wide, height 0.5 to
  12 m, 5 brightness levels, up to 42 products in up to 3 columns on one page, and a slideshow of 10 to 60 seconds
  per screen.

## Loading
- **MOD-010** The scripts load in modDesc order without a Lua error. Loading registers one mod event listener (with
  update and draw), the network events `StorageMonitorSettingsEvent` and `StorageMonitorGraphEvent`, and adds the
  monitor's keys to the player's global action events.
- **MOD-011** The specialization's prerequisites are always met. It listens to `onLoad`,
  `onPostFinalizePlacement`, `onDelete`, `onReadStream` and `onWriteStream`, registers the functions
  `storageMonitorTriggerCallback`, `setStorageMonitorSettings`, `setStorageMonitorSize`, `getStorageMonitorSettings`
  and `rescanStorageMonitor`, and overwrites `updateInfo`.
- **MOD-012** The placeable XML keys are registered under `placeable.storageMonitor` with these defaults: `#width`
  2.4, `#drawDistance` 45, `#searchRadius` 40, `mount#mode` "ground", `mount#bottom` 2, `mount#lowerExtent` 0.85;
  plus the nodes `#screenNode`, `#playerTrigger`, `#barTemplate`, `#iconTemplate`, `#glassNode`, `#collisions`,
  `mount#node`, the `back` screen's four nodes and `#maxWidth`.
- **MOD-013** The savegame keys are registered under `placeables.placeable(?).FS25_DigitalDTM.storageMonitor` (the
  mod's name, then `.storageMonitor`): the picked storage, connected, size, height, brightness, theme, title, mode,
  alerts, nearly full level, price alert, slideshow, message, products shown and the history.
- **MOD-014** The shipped Lua is Lua 5.1: no `pcall` or `xpcall`, no `goto`, no `//`.

## Texts
- **MOD-020** There is a translation file for each of the game's 27 languages (br cs ct cz da de ea en es fc fi fr hu
  id it jp kr nl no pl pt ro ru sv tr uk vi); each has every English text, with the same placeholders.
- **MOD-021** Every text the scripts and the placeables use (including the texts built from a production line's or a
  bunker's state, and the `input_` text of every action) is in the English, German and French files.
- **MOD-022** A text is the game's translation when there is one, else the script's own English, else its key. The
  script's own English equals `translation_en.xml` for every text.
- **MOD-023** Every text of the translation files is used: by the scripts (also as a text built from a production
  line's or a bunker's state), the placeables, the store data or modDesc, or as the `input_` text of an action.
