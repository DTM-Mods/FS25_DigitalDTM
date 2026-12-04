# Patch notes

## 1.4.2.3

- Fixed: one of something is now written in the singular: "1 field ready, rain in 2 h" (was "1 fields ready"), and
  on the All farms screen "1 field", "1 vehicle" and "1 animal". Languages without a plural, or that put the number
  after a label, read as before.
- Fixed: a long title at the top of a board (a long translation of "READY TO HARVEST", for example) shrinks to fit,
  but was sometimes still cut short by one letter. It now fits whole.
- A screen texture of a theme that fails to load is written to the log once, not again each time the theme is picked.
- Texts: the unused text "Growing" is gone from the translation files, and the script's own English for the bunker
  silo's "Ready" and the "Screen shows" dialog now matches the English text file.

## 1.4.2.2

- Fixed: another farm's animal pen whose storage is open to everyone showed up in the screen's list as a silo.
  Animal pens are only listed for the farm that owns them.
- Fixed: a screen that belongs to no farm (owned by the spectators) shows your own farm, but never sent its alerts
  as game messages, even with "On the screen and as a message". It now does, like a screen of your own farm.

## 1.4.2.1

- Bigger screens: the size setting now goes up to 12 m wide (7.2, 8.4, 9.6 and 12 m are new). The Kiosk
  goes up to 3 m and the Wall up to 6 m, so a pedestal or two posts do not hold a giant screen. Every size has
  its own collision, as before. A Kiosk or Wall saved at a bigger size comes back at its largest size.

## 1.4.2.0

- Test build only, do not use: its models came from the wrong exporter and the game cannot load them
  (GIANTS TestRunner failed). 1.4.2.1 is the same version with working models.

## 1.4.1.3

- The changelog in the mod's in-game description (all languages) now covers the biogas plant fix of 1.4.1.2.
  No other changes.

## 1.4.1.2

- Productions are now taken from the game's own production list (the one in the in-game production menu), so the
  monitor sees productions it missed before: the biogas plants of the Pumps N' Hoses DLC and mods built on it,
  such as PlanET PnH (#1). A plant shows the way the production menu shows it: one fermenter and one power plant
  entry per plant, however many fermenters stand there. They are in "All my productions", "What my productions
  need" and the profit screen, and each has its own screen.

## 1.4.1.0

- New screen "What my productions need" (pick it like the other farm screens): a row for every input of every
  production of the farm. Inputs a switched-on line needs that are empty are red with a blinking stripe and come
  first, low ones (under 25 % or out within 3 in-game hours) are amber, then the ones with enough; inputs only an
  off line uses are gray. Each row shows how much it takes to fill up, how long the stock lasts and how much of it
  your silos hold; empty and low inputs are also alerts.
- Silo Mount, Wall Mount and Hanging: the height can be set again in the monitor's settings ("Height", bottom
  edge 0.5 to 12 m above the ground). The screen still grows upwards from it when you change its size.
- Hitbox: the collisions are now switched only after the game has put the monitor into physics, every size's
  collision counts for selecting it in construction mode, and they move with the height.

## 1.4.0.5

- New name: Better Digital Display. The screens no longer show a name in the footer; the green theme is now just "Green".
- Description in GIANTS' ModHub layout (category, price, upkeep or hotkeys at the top).
- New mod icon in the ModHub standard.
- Shop images without mipmaps, as ModHub wants.

## 1.4.0.4

- Updated for the current game version: modDesc descVersion 116 (the game build of 2026-10-27; GIANTS TestRunner 0.9.24 accepts only 116).

## 1.4.0.3
- Meets the GIANTS ModHub checks (TestRunner): textures, icon and modDesc brought up to date.
- Errors are no longer hidden: they show in the log. A monitor that hits an error is switched off.
