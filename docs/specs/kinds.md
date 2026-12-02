# Single buildings (KIND)
The top panel of a screen that shows one building (or all silos of the farm): how full a silo is, a production's
lines, an animal pen's animals and supplies, bunker silos, sheds, beehives and the farm's money. The product list
under it is in screen.md.

## Silos
- **KIND-001** A silo's panel says "CAPACITY" with the percent full in big numbers in the level's color ("--" when
  there is no capacity), "USED <amount>", "TOTAL <capacity>" when there is one, and "FREE <room>" in green.
- **KIND-002** A bar across the panel has a piece per product in its color, in the list's order, scaled to the
  capacity (or to the amount stored when that is more), then the free room; under it a thin bar of the fill level
  in the level's color.
- **KIND-003** On the right under the bar: how fast it fills or empties and when it is full or empty
  ("+50,000 l/h   FULL IN 17 h", accent when rising, amber when falling, red when less than 6 h are left), else
  "<n> PRODUCTS".

## Productions
- **KIND-010** Each line of a production has a state: Running, Missing inputs, Output full, or Off (also every line
  that is switched off). The state's text is the game's own status text when it has one. A line is named by its
  name, else its main product, else its id.
- **KIND-011** The panel says "RUNNING" and "<running>/<lines>" (green when all run, amber when some, red when none),
  then up to six lines in two columns, each with a square in its state's color (running green, missing amber, full
  red, off dim) and the state's text; with more than six lines the sixth place says "+<n> more".
- **KIND-012** Under the number: "No water" in red for a greenhouse without water, else the input that runs out
  first, "<input>: empty in <time>" (red under 6 h, else amber).

## Animal pens
- **KIND-020** The panel says "ANIMALS" and "<animals>/<places>", amber when the pen is full, else green.
- **KIND-021** Then up to six conditions: Food first (the pen's food of its food capacity), then the game's condition
  list (disabled ones left out), each with its title, the game's value text or a percent, and a bar: red under 20 %,
  amber under 50 %, green above; a tank that should not run full (manure, slurry) is colored like a fill level.
- **KIND-022** "Food for <time>" when the food lasts: the pen's own liters per hour times the game's time scale, else
  how fast the food fell (more than 1 l per hour); red under 12 h, amber under 48 h, else green.

## Bunker silos and sheds
- **KIND-030** A bunker silo is filling (its compaction in percent), fermenting (its fermentation in percent,
  rounded up) or ready (fermented or being emptied, 100 %), in accent, amber and green.
- **KIND-031** One bunker silo shows its state in capitals, its percent big, "IN THE SILO <amount>", a bar and the
  state; a row of them shows "<ready>/<count>" (green when one is ready, else amber) and a cell per bunker
  "<number>  <state>" with its percent and a bar.
- **KIND-032** A shed shows "CAPACITY" with the percent of its places taken in the level's color,
  "STORED  <n> / <places>", a bar, "USED <amount>" and "<n> PRODUCTS".

## Beehives
- **KIND-040** The beehives' panel shows the number of hives, the honey per day (the hives' honey per hour times 24),
  the status (Producing, or Winter break when the game's beehives don't produce), the bees (Flying or Resting), the
  pallet spot (OK in green, Full or None in red) and, when honey sells somewhere, "Worth per day" at the best price.
- **KIND-041** With nothing in the list the beehives' screen says "Honey goes onto pallets at the pallet spot".

## The farm's money
- **KIND-050** "My farm's money" shows the balance big (green, red when negative), the loan (amber when there is one),
  the credit left (the loan limit less the loan, "--" without a limit), "Income today" with a "+", "Costs today" and
  "Today", the net, signed and green or red.
- **KIND-051** Its list is today's finances by category, in the game's order of categories: amounts under 0.5 left
  out, the biggest first, each with the game's category name (else the key split into words, "New Vehicles Cost"),
  the amount signed ("+$42,000" in green, "-$150,000" in red) and a bar against the biggest; heads TODAY and AMOUNT.
  Without any it says "No income or costs today yet".
- **KIND-052** The money screen shows no price board when the screen is set to prices, and all its categories
  whatever products are picked (in history mode it shows the balance's history, see HIST-021).
