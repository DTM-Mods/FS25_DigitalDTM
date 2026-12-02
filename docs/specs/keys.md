# Keys and the trigger (KEY)
What a player can do in front of a monitor: the activate key for its menu, the info box, and the keys for pages and
screens. The keys and their defaults are declared in modDesc.xml (MOD-004).

## In front of a monitor
- **KEY-001** Walking into a monitor's trigger offers the activate key "Monitor settings", which opens its menu (see
  SET-001); that monitor is then the one the keys act on. Walking out takes both away. Only the local player's own
  walking counts.
- **KEY-002** The monitor's info box says "Showing: <title of the entry shown>", or "Showing: No storage nearby".

## Pages
- **KEY-010** Page Up and Page Down turn to the previous and the next page of the monitor the player stands at, round
  from the last to the first.
- **KEY-011** After a page key the pages stay where they are for 30 seconds before they turn by themselves again (the
  page timer bar then shows that time, in amber), and the slideshow waits too.
- **KEY-012** The page keys are shown only while the player stands at a monitor with more than one page.

## Screens
- **KEY-020** Home and End switch to the previous and the next screen. In a slideshow they go to its previous or next
  screen for this player only, and its timer starts again.
- **KEY-021** Without a slideshow they pick the previous or next entry of the pick list, round from the last to the
  first (from no current one: the first or the last); this is a setting everyone sees.
- **KEY-022** The screen keys are shown while the player stands at any monitor.

## The keys themselves
- **KEY-030** The keys are added to the player's on-foot actions when the game registers them, with a high text
  priority, and start hidden.
- **KEY-031** An error in the keys' update reaches the game's log; on the next frame the monitor keys are switched off
  with one log line ("monitor keys switched off after the error above").
