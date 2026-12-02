# All my animal pens (PEN)
The board with every animal pen of the farm: animals, the supplies running lowest, full tanks and how long the food
lasts. A pen's own screen is in kinds.md (KIND-020 to KIND-022).

## A row
- **PEN-001** A row per animal pen of the farm with "<animals>/<places>" as value (amber when the pen is full, else
  the text color). Its middle text lists full tanks first ("<tank> is full", a tank that should not run full at 95 %
  or more), then the food and the supplies (water, straw), lowest first, as "<name> <n>%"; the game's other
  conditions (productivity) are left out.
- **PEN-002** The row's color and bar are its lowest food or supply: red under 20 %, amber under 50 %, else green; its
  middle text is red with a full tank or a red supply. The pen lowest on a supply comes first.
- **PEN-003** The icon is the pen's product (milk, eggs, wool: the lowest of them by fill type), and its manure or
  slurry only when it makes nothing else.

## The top panel and the alerts
- **PEN-010** The top panel: ANIMALS with all the farm's animals big, and the cells Pens, Places
  ("<animals>/<places>"), "Low food" and "Low water, straw" (under 10 %, red when any), "Tanks full" (amber when any)
  and "Food lasts" (the shortest of the pens, red under 12 h, amber under 48 h, else green; "--" without); the heads
  are PEN, SUPPLIES and ANIMALS.
- **PEN-011** Alerts: "<pen>: Low <supply>: <n>%" for food or a supply under 10 %, and "<pen>: <tank> is full".
