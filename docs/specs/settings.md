# Settings (SET)
The monitor's menu (the activate key in front of the screen), what each setting offers and does, the values it
takes, and how the settings are saved and synced in multiplayer. Screen size and height are in mount.md.

## The menu
- **SET-001** The menu "Better Digital Display" says "Showing: <entry>" ("No storage nearby" without one) and offers,
  in this order: "Write the message" (only on the message board), "Pick the storage (now: <entry>)", the connected
  silos ("Also show the silos connected to it", or "Show only this silo" while on), "Screen size (now: <w> m wide)"
  (models that can be resized), "Height (now: <h> m above the ground)" (raised mounts), "Brightness (now: <level>)",
  "Colors (now: <theme>)", the title ("Title (now: <title>)", or "Title: type your own"), "Screen shows (now:
  <mode>)", "Products shown (now: <all, a product, or <n> products>)" (only for a building's screen, not the money
  screen, a board or the message board), "Alerts (now: <level>)", "Nearly full from (now: <n>%)", "Price alert (now:
  <product> from <price>, or Off)" and "Slideshow (now: <n> screens, <s> s each, or Off)".
- **SET-002** Opening the menu looks for the storages nearby first. In every list the current choice is marked with
  "  <".
- **SET-003** A dialog opens on the next frame on which no other dialog is visible, so one dialog can follow another.

## Storage
- **SET-010** "Pick the storage" offers "Always the nearest", then up to 20 entries nearby as "<name>  (<n> m)", then
  every farm screen by name. The text says the slideshow shows its own screens while one runs.
- **SET-011** Picking an entry remembers its spot; "Always the nearest" forgets the pick (see STORE-010, STORE-011).
- **SET-012** The connected silos entry switches "connected" on or off (see STORE-012).

## Look
- **SET-020** Brightness offers "Very dim", "Dim", "Normal", "Bright" and "Very bright" (see DISP-062); a new monitor
  is Normal.
- **SET-021** Colors offers "Night blue", "Green", "Amber terminal" and "Daylight" (see DISP-060); a new monitor is
  Night blue.
- **SET-022** The title is typed in the game's text dialog, at most 40 characters, spaces at either end dropped; an
  empty title shows the entry's own name (see DISP-001).

## What the screen shows
- **SET-030** "Screen shows" offers "Storage" (the default), "Prices" (see PRICE-010) and "History (24 h)" (see
  HIST-011).
- **SET-031** "Products shown" offers "All products", up to 20 of the screen's products, each ticked ("[x]") or not
  ("[  ]"), and "Done". Choosing a product ticks or unticks it and the list opens again; at most 8 are ticked.
  "All products" clears the ticks; "Done" closes it.
- **SET-032** With products ticked the list shows only those; the top panel still counts the whole storage.
- **SET-033** The menu shows the products shown as "all", the product's name when one is ticked, or "<n> products".
- **SET-034** With exactly one product ticked and that product there, it is shown big (see DISP-040), except on the
  price board, which lists it.

## Alerts
- **SET-040** Alerts offers "Off", "On the screen" (the default) and "On the screen and as a message" (see ALERT-010,
  ALERT-020).
- **SET-041** "Nearly full from" offers 70, 75, 80, 85, 90 (the default), 95 and 100 %; it sets the nearly full alert
  and the fill level colors (see DISP-063).
- **SET-042** "Price alert" offers "Off", then up to 20 products that sell somewhere, "<product> (now <price per
  1000 l> at <station>)": the products on the screen, else those of all the farm's silos. Without any, its text says
  "Nothing here sells anywhere. Pick a storage with products first."
- **SET-043** After the product it offers prices 5, 10, 15, 20, 30 and 50 % above today's best price per 1000 l,
  rounded to whole money, "From <price> (+<n>%)"; the alert is then that product and price.

## Slideshow
- **SET-050** "Slideshow" offers "Time per screen (now: <s> s)" (or "now: off"), then every entry of the pick list
  ticked or not, and "Done". Choosing an entry ticks or unticks it (at most 8 screens) and the list opens again;
  ticking a screen while the slideshow is off sets 20 seconds per screen.
- **SET-051** The time per screen offers "Off: show the picked storage", 10, 20, 30 and 60 s.
- **SET-052** With a time and at least one screen the slideshow runs: with two or more screens the monitor shows the
  next one every time its time is up, starting with the first, but not while a player holds the pages; with one
  screen it shows that one. When the screens or the time change it starts again at its first screen.

## Values
- **SET-060** Every value is kept within its range when set: brightness 1 to 5, colors 1 to 4, screen shows 1 to 3,
  alerts 1 to 3, nearly full 50 to 100 %, the slideshow time 1 to 5 and up to 8 of its screens, up to 8 products
  shown, the title 40 characters and the message 240. A price alert needs a product and a price above 0.
- **SET-061** A change of the settings goes back to page 1, measures the title again and looks for the entry on the
  next update.

## Saving and multiplayer
- **SET-070** The settings are saved with the savegame and read back when it loads: the pick (as a spot), connected,
  size, the height (raised mounts only), brightness, colors, title (when set), screen shows, alerts, nearly full,
  the price alert (when set), the slideshow's time and screens, the message and its time (when set), and the products
  shown.
- **SET-071** A change made on a player's game goes to the server, which applies it and passes it on to every other
  player; a change on the server goes to every player. Every player sees the same settings.
- **SET-072** A player who joins gets every monitor's settings and the server's history with it.
