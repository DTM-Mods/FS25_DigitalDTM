# Rates and history (HIST)
How fast a storage fills or empties, when it is full or empty, the history graph of the last in-game day, and the
history the server keeps for every player. Times are in-game hours.

## Rates
- **HIST-001** A monitor keeps a sample of the levels every 5 in-game minutes for the last 2 in-game hours. The rate
  (of the whole storage, of each product and of a pen's food) is the change since the oldest sample over the time
  between; there is none until the samples span a quarter of an hour.
- **HIST-002** The samples start again when the screen shown changes, when the in-game time goes back, or when it
  jumps more than 2 hours ahead.
- **HIST-003** The time left is the level over the rate when it falls (to empty), or the room over the rate when it
  rises and there is a capacity (to full); a rate under 1 l per hour has no time left.
- **HIST-004** Durations read "<n> min" under an hour (at least 1), "<n.n> h" under 10 hours, "<n> h" under 48 hours,
  else "<n.n> days".
- **HIST-005** In the one-column list a product whose rate is 1 l per hour or more shows it right of its bar
  ("+50k/h" in green when rising, amber when falling); the bars of that page then end shorter to make room.
- **HIST-006** A monitor keeps rates and history per screen, so a slideshow doesn't start them again at every turn; a
  screen whose building is gone drops out.

## The graph
- **HIST-010** For the graph a monitor keeps a sample every half in-game hour for the last 24 in-game hours: how full
  the storage is (with its capacity), a shed's number of bales or pallets (with its places), the farm's balance on
  the money screen. It starts again when the time goes back or jumps more than 24 hours ahead.
- **HIST-011** With "Screen shows: History (24 h)" the graph takes the list's place (no pages): 48 columns, the newest
  one now ("now", "-12 h", "-24 h" under it), headed "LAST 24 IN-GAME HOURS" and "NOW <value>". Half hours without a
  sample are empty columns.
- **HIST-012** With a capacity a column is the percent full in the fill level's color, on a 0 to 100 % scale; without
  one it is the amount in the accent color on a scale from the lowest (0 or below) to 8 % above the highest, labeled
  with short numbers.
- **HIST-013** Until there are two samples the graph says "The graph fills over the next in-game day".
- **HIST-014** Boards have no graph (see FARM-010).

## Money
- **HIST-020** The money screen's history is the farm's balance: green columns above 0, red below, "NOW <money>".
- **HIST-021** In history mode the money screen shows the balance's graph in place of the day's finances.

## The server's history
- **HIST-030** Every 15 seconds the server reads, for every monitor, the screen it has picked (else the nearest, not a
  slideshow's), as the monitor's farm; not boards and not the message board. It looks for that screen again every
  2 minutes and at once when the pick changes.
- **HIST-031** Each new half-hour sample goes to every player as an event; a history that just started (another
  screen, or the time jumped) starts again on every player's game too.
- **HIST-032** The server's history is saved with the savegame (the screen's spot as "<x>,<z>" with one decimal, and
  each sample's time, value and capacity) and sent to every player who joins.
- **HIST-033** The graph shows the server's history when it belongs to the screen shown, else the monitor's own.
- **HIST-034** A monitor whose reading on the server stopped in an error keeps no history from then on, with one log
  line ("no history kept for a monitor after the error above").
