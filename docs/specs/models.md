# The models (MODEL)
The seven monitors in the shop: their store data, the screen each one has, the nodes the script uses in its i3d
and the collisions for every screen size. The file names are the old ones: `monitor_wallMount` is the Silo Mount,
`monitor_buildingMount` the Wall Mount.

## Store data
- **MODEL-001** The shop names (English) are "Better Digital Display (Kiosk)", "(Wall)", "(Billboard)",
  "(Two-Sided Billboard)", "(Silo Mount)" for `monitor_wallMount`, "(Wall Mount)" for `monitor_buildingMount` and
  "(Hanging)", each from its `$l10n_shopItem_storageMonitor_<model>` text.
- **MODEL-002** Price and upkeep (`dailyUpkeep`): Kiosk 3,500 / 2, Wall 6,500 / 3, Billboard 12,000 / 5, Two-Sided
  Billboard 18,000 / 7, Silo Mount 6,000 / 3, Wall Mount 5,500 / 3, Hanging 5,500 / 3.
- **MODEL-003** Every model has lifetime 1000, brand NONE, category `placeableMisc`, the function text
  `$l10n_function_storageMonitor`, the shop image `store/store_<model>.png`, the brush Buildings > Tools
  (`placeable` / `buildings` / `tools`), can't be renamed, is bought with the farmland, is rotated by hand (no random
  rotation), needs no leveling, and has the info trigger `infoTrigger`.

## The screen
- **MODEL-010** Screen width as bought, largest width offered and reading distance: Kiosk 1.2 m / 3 m / 30 m, Wall
  2.4 / 6 / 50, Billboard 4 / 12 / 90, Two-Sided Billboard 4 / 12 / 90, Silo Mount 2.4 / 12 / 50, Wall Mount 2.4 /
  12 / 50, Hanging 2.4 / 12 / 50. Every model looks for storages within 40 m.
- **MODEL-011** Kiosk, Wall and both Billboards stand on the ground (mount mode `ground`); the Silo Mount and the
  Wall Mount are raised mounts (mode `silo`) with their bottom edge 2 m above the ground, the Hanging one 2.5 m; all
  three have the lower extent 0.846.
- **MODEL-012** Only the Two-Sided Billboard has a second screen on its back, with its own bar template, icon
  template and glass.
- **MODEL-013** The README's model table matches the XML: Kiosk 1.2 m, 3,500, 30 m; Wall 2.4 m, 6,500, 50 m;
  Billboard 4 m, 12,000, 90 m; Two-Sided Billboard 4 m, 18,000, 90 m; Silo Mount 2.4 m, 6,000, 50 m; Wall Mount
  2.4 m, 5,500, 50 m; Hanging 2.4 m, 5,500, 50 m.

## The i3d
- **MODEL-020** Every model loads its own `i3d/monitor_<model>.i3d`, and every `i3dMapping` of its XML resolves to the
  node of that name in the i3d.
- **MODEL-021** The bar and icon templates are children of the screen node, and the screen and glass are children of
  the mount node, so a resized mount resizes them with it.
- **MODEL-022** The `collisions` group of each model holds exactly one collision per screen size it offers, named
  `collision_<width in cm>` (`collision_080` to `collision_1200`; the Kiosk up to `collision_300`, the Wall up to
  `collision_600`).
- **MODEL-023** The screen material uses the game's `glowShader` (variation `staticLight`) with the night texture
  `textures/screen_night.dds` and `lightControl` 0.25; the bar material uses the same shader with an `emitColor`.
