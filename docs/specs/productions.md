# The farm's productions (PROD)
Three boards about the farm's productions: all of them on one screen, what their inputs need, and what each running
line earns. Which productions the farm has is in storages.md (STORE-020).

## All my productions
- **PROD-001** A row per production of the farm with "<running>/<lines>" as value and bar, and a status: "No water"
  for a greenhouse without water, else "Missing: <the empty inputs by name>" (or "Missing inputs") when a line misses
  inputs, else "Output full" when a line's output is full, else "Running", else "Off".
- **PROD-002** No water, missing inputs and output full are red, come first and are alerts ("<production>:
  <status>"); running productions come next, then the others. The value is green when every line runs, amber when
  some, red for a production with a red status and none running, else dim.
- **PROD-003** The icon is the production's main product, else its first output.
- **PROD-004** The top panel: "RUNNING" with "<running>/<lines>" over all productions (green when all run, amber when
  some, red when none), and the cells Productions, "Missing inputs", "Output full", "No water" (each red when any) and
  Idle (productions with no line running, amber when any); the heads are PRODUCTION, STATUS and LINES.

## What my productions need
- **PROD-010** A row per input of every production of the farm, titled "<production>: <input>". An input is "No line
  uses it now" (dim) when no switched-on line uses it, else "Empty" (red, its stripe blinking) under 1 l, else "Low"
  (amber) under 25 % of its room or when it lasts less than 3 in-game hours, else "Enough" (green).
- **PROD-011** How fast an input goes is the switched-on lines' amount per cycle times their cycles per hour (or per
  minute times 60), split evenly between the switched-on lines when they share the production's throughput, times
  the game's time scale; how long it lasts is its level over that.
- **PROD-012** The middle text is the state, "lasts <time>" when a switched-on line uses it and it isn't empty, and
  "silos: <volume>" when it is used and the farm's silos hold the product; the value is how much it takes to fill up (its capacity less its level; "full" when
  nothing). The capacity is the storage's for that product, else its per-product capacity, else its capacity.
- **PROD-013** Empty inputs come first, then low ones, then enough, then unused; within each the one that runs out
  first. Empty and low inputs are alerts, "<production>: <input> - <state>".
- **PROD-014** The top panel: "INPUTS EMPTY" with their number big (red when any, else green), the note "First:
  <production>: <input>" (the input that runs out first), and the cells Productions, Inputs, Empty, Low and "To fill
  up" (the room of the inputs in use); the heads are "PRODUCTION: INPUT", STATUS and "TO FILL UP".

## Production profit
- **PROD-020** A row per switched-on line of every production: its outputs per hour at their price, less its inputs
  per hour at their price, less its running cost per hour, as "+$30/h" (green) or "-$12/h" (red), titled
  "<production>: <line>" (the line's name, else its main product's). The middle text is "in <money>  out <money>
  upkeep <money>".
- **PROD-021** A product's price is its best selling price, else the game's base price times the economy's price
  factor, else 0.
- **PROD-022** A line missing inputs still counts, its middle text starting with "Missing inputs, " in amber. The
  most profitable line comes first; the bar is the profit over the outputs' worth.
- **PROD-023** The top panel: "PROFIT PER HOUR" big (green, red when negative), the note "Best: <line>", and the
  cells "Per day" (24 hours), Lines, "Losing money" (red when any) and "Missing inputs" (amber when any); the heads
  are LINE, "PER IN-GAME HOUR" and PROFIT.
