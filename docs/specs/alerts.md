# Alerts (ALERT)
What needs attention at the screen shown, how the screen shows it, and when it becomes a game message. The boards'
own alerts are in their areas (FIELD-022, WX-031, FLEET-021, PEN-011, PROD-002, PROD-013).

## What is an alert
- **ALERT-001** A storage without a panel of its own (a silo, a manure heap, all silos of the farm) with a capacity is
  an alert from the monitor's nearly full level: "Nearly full: <n>%", and "Full" at 100 %.
- **ALERT-002** At a production an input under 1 l is "<product> is empty". At a production or an animal pen a
  product at 98 % of its capacity or more is "<product> is full" when it is a production's output (not an input) or
  milk, eggs, wool, manure or slurry.
- **ALERT-003** A greenhouse without water is "No water"; a production with a line missing inputs while none of its
  inputs is empty is "Missing inputs".
- **ALERT-004** At an animal pen the food or a supply under 10 % is "Low <name>: <n>%", and a tank that should not run
  full at 95 % or more is "<tank> is full"; the game's other conditions are no alerts.
- **ALERT-005** A shed whose bales or pallets fill the nearly full level is "Nearly full: <n>%"; beehives without a
  pallet spot say "No honey pallet spot", with a full one "Honey pallet spot is full"; the money screen with a
  negative balance says "Account overdrawn".
- **ALERT-006** A board's problems are its alerts, in its order, before the others.
- **ALERT-007** The monitor's price alert is an alert on any screen it shows: "<product> sells for <price per
  1000 l> at <station>" as soon as the best price per 1000 l reaches the price set.

## On the screen
- **ALERT-010** With alerts on, a red stripe under the header blinks (on for 650 of every 1000 ms) and the footer
  says "! <alert>" in red, shortened to fit (less wide when there are pages); several alerts take turns every 3
  seconds, each with "(<n>/<count>)".
- **ALERT-011** With alerts off nothing is shown, and the alerts known so far are forgotten.

## Game messages
- **ALERT-020** With "On the screen and as a message" each alert that is new since the last reading of that screen
  becomes a critical game message "<title>: <alert>" (the price alert: its text alone); what is already there at a
  screen's first reading is not announced.
- **ALERT-021** Only a monitor of the player's own farm gives messages; a monitor of another farm never does. A
  monitor without an owner or owned by the spectators shows the player's own farm (FARM-020) and gives messages too.
- **ALERT-022** The same alert at the same screen is announced at most once every 10 minutes, also from several
  monitors; a price alert once for all monitors.
