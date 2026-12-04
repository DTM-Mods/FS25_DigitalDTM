# My fields and the map (FIELD)
The board of the farm's fields: the crop on each field and how far it is, what each field needs, the expected
harvest, the harvest window, and the map of the fields. Fields are the ones whose farmland the farm owns.

## The crop
- **FIELD-001** Every field whose farmland the farm owns gets a row; other farms' fields are left out. The crop and
  its growth are read at the middle of the field, and the field's ground is read fresh at the same spot.
- **FIELD-002** A crop's stage: none without a crop or growth 0; harvested at its cut state; withered when the game
  says so, or past its last harvest state; prepare between its preparing states; ready between its harvest states;
  else growing, with its progress the growth over the first preparing state (else the first harvest state).
- **FIELD-003** The value of a row is the stage: "Harvest" in green, "Prepare" in amber, "Withered" in red,
  "Harvested" and "No crop" dim, and "Growing <n>%" in the accent color. Every stage but none and harvested has a
  bar of the progress in that color.
- **FIELD-004** Rows are sorted: ready, prepare, withered, harvested, no crop, then growing; growing fields the most
  grown first, the others by field number.
- **FIELD-005** A row is titled "Field <number>  <crop>" ("Field <number>" without a crop), with the crop's HUD image
  as its icon and the crop's color as its square (the track color without a crop).

## What a field needs
- **FIELD-010** A field needs "Lime" when the game requires lime and its lime level is 0; "Plow" when plowing is
  required, its plow level is 0 and its crop is not in the growing stage; "Fertilizer <n>%" (how far fertilized) before or while it grows
  when it has less than the most; "Roll" before or while it grows when it is to be rolled; "Weeds" while it grows
  when weeds are on and it has some.
- **FIELD-011** What a field needs is the row's middle text, joined with ", ", in amber; such a field counts as
  needing work. Otherwise the middle text is the expected harvest, else the field's area ("17.0 ha", or the game's
  area unit).
- **FIELD-012** The expected harvest of a growing, ready or prepare-stage field is the crop's liters per square meter
  times the area times its harvest multiplier, "~<volume>", followed by its worth at today's best price when it sells
  somewhere.

## The top panel and the alerts
- **FIELD-020** The top panel says "READY TO HARVEST" with the number of fields ready or to prepare in big numbers
  (green when there are any), and the cells Fields, Area, "Harvest worth" (the sum, "--" when nothing sells), "To
  sow" (no crop or harvested; amber when any), "Need work" (amber when any) and Withered (red when any); the heads are
  FIELD, NEEDS and STATE.
- **FIELD-021** The note under the number is the harvest window: "Raining now", "Dry for a day or more" (green), or
  "Dry for <n> h" (amber at 6 h or less, else green), from the weather's forecast (see WX-030).
- **FIELD-022** Alerts: "Field <n>: <crop> ready to harvest" for each field ready or to prepare (more than three:
  one "<count> fields ready to harvest"), then "Field <n>: the crop has withered", then "<count> fields ready, rain in
  <h> h" ("1 field ready, rain in <h> h" for one) when fields are ready and it rains within 6 hours.

## The map
- **FIELD-030** "Map of my fields" draws every field of the farm in the lower panel as a grid of cells, 72 cells
  across the map area, keeping the fields' proportions. A field's shape is its border on the map, else a square of
  its area around its middle.
- **FIELD-031** Each field is in the color of its row's value (its stage), with its number on it when it covers at
  least 4 cells; a legend shows Harvest, Prepare, Growing, Withered and "To sow". Without fields it says "Your farm
  has no fields".
- **FIELD-032** The grid is worked out once and kept until the farm's set of fields changes. The map's top panel is
  that of My fields.
