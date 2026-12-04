# Screens of the whole farm (FARM)
The screens that show the whole farm instead of one building: which there are and when, how a board (a screen with
rows instead of products) is laid out, whose farm a monitor shows, the message board and the board of all farms. The
other boards' own rows are in fields.md, weather.md, vehicles.md, contracts.md, productions.md, pens.md and prices.md.

## Which there are
- **FARM-001** The farm's screens come after the storages nearby in the list of entries, in this order: "All silos of
  my farm", "My farm's money", "My fields", "Weather", "My vehicles", "My contracts", "All my animal pens", "All my
  productions", "What my productions need", "When to sell", "Production profit", "Contracts to take", "All farms",
  "Map of my fields", "Message board".
- **FARM-002** Each is only there when it has something to show: all silos and when to sell when the farm has a silo
  or silo extension (wherever it stands); money and all farms when the game's farm manager is there; my fields and
  the map when the field and farmland managers are; the weather when the game has one; my vehicles when there is a
  vehicle list; my contracts and contracts to take when the mission manager is; all pens when the farm owns an animal
  pen; all productions, what they need and the profit when the farm owns a production. The message board is always
  there.
- **FARM-003** A farm screen is not limited by the search radius: the farm's pens and productions anywhere on the map
  are on it. Each farm screen is picked by its own fixed spot that no building has, so a pick of it stays.

## Boards
- **FARM-010** Fields, weather, vehicles, contracts, all pens, all productions, what they need, when to sell, profit,
  contracts to take, all farms and the field map are boards: rows instead of products, no rates, no price board and
  no history graph. The products-shown setting and the price board setting don't change them.
- **FARM-011** A board's rows are sorted by their rank, then by their order number, then by their title.
- **FARM-012** An empty board says what is missing: "Your farm has no fields" (fields and the map), "No forecast",
  "Your farm has no vehicles", "No contracts running", "Your farm has no animal pens", "Your farm has no productions"
  (all productions and what they need), "Nothing in your silos sells anywhere", "No production line is switched on",
  "No contracts to take right now", "No farms".
- **FARM-013** In one column a row shows its icon (else a square in its color), its title, the middle text, a bar
  when it has a ratio and its value on the right, under three column heads. In two or three columns it shows the
  icon, the title and the value with a thin bar underneath, under the first and last heads.
- **FARM-014** A row to act on has a stripe in its color left of it; an urgent one blinks (on for 650 of every
  1000 ms).
- **FARM-015** The top panel of a board shows a label, a big number in its color, an optional note under it, and up
  to six cells (title and value) in two columns. A label too wide for its place first shrinks until it fits whole
  (down to size 0.019); only a label still too wide at 0.019 is shortened.
- **FARM-016** My fields, the map and my vehicles are read at most every 10 seconds, and all farms likewise, once for
  all monitors of the same farm; the other boards are read at each reading of the monitor.

## The owner's farm
- **FARM-020** A monitor shows the data of the farm that owns it, to everyone who looks at it: a player of another
  farm sees the owner's fields, vehicles, money, contracts and silos. A monitor without an owner (or owned by the
  spectators) shows the farm of the player looking, else the mission's farm, else farm 1. After the reading the
  player's own farm applies again.
- **FARM-021** On "All farms" the board's place is the owner's farm, while "(you)" marks the farm of the player
  looking at it.

## The message board
- **FARM-030** On the message board, "Write the message" comes first in the menu. It opens the game's text dialog
  (up to 240 characters); spaces at either end are dropped, an empty text clears the message, and the in-game time
  it was written is kept with it.
- **FARM-031** The message fills the lower panel at the largest of the sizes 0.070, 0.060, 0.052, 0.045, 0.039, 0.034
  and 0.030 at which it fits, word-wrapped to 1.40 wide; "|" starts a new line, and a single word too long for a
  line is shortened with "..".
- **FARM-032** The top panel says "Written on day <day> at <HH:MM>" of the in-game time it was written.
- **FARM-033** Without a message the screen says "Nothing written yet" and "Stand here and press the activate key to
  write a message".

## All farms
- **FARM-040** "All farms" has a row per farm of the game but the spectators, titled with its name ("Farm <id>"
  without one; "<name> (you)" for the farm of the player looking), with the farm's color as its square (else accent
  for the board's farm, dim for the others). The middle text is "<n> fields (<area>)  <n> vehicles  <n> animals",
  each part in the singular for 1 ("1 field (<area>)", "1 vehicle", "1 animal"): the fields on its farmland, its
  vehicles as My vehicles counts them (see FLEET-001) and the animals in its pens. The value is its balance ("--"
  when the game doesn't give one), in the accent color for the board's farm, else the text color. The richest farm
  comes first, farms without a balance last; the bar is the balance over the richest one's (none below 0).
- **FARM-041** The top panel: "MY PLACE" with the board's farm's place "#<n>" big (green when first, else accent;
  "--" without one), the note "of <n> farms", and the cells "My balance" (accent, "--" without one), Richest (the
  first farm's title) and Farms; the heads are FARM, "FIELDS  VEHICLES  ANIMALS" and BALANCE.
