# My vehicles (FLEET)
The board of the farm's vehicles: which are at work, their fuel and damage, the ones that need the player first,
and the alerts for helpers low on fuel and badly damaged vehicles.

## Which vehicles
- **FLEET-001** The board lists the farm's own driven vehicles, owned or leased: not implements or trailers
  (attachable), not horses (rideable), not pallets, sapling pallets, big bags, locomotives or conveyor belts, not a
  contract's loaned vehicles, not vehicles the game hides from its vehicle overview, not vehicles being deleted, and
  not other farms' vehicles.

## A row
- **FLEET-010** A vehicle's status: "Helper working" (accent) while a helper drives it, "In use" (green) while a player
  drives it, "Engine on" (green), else "Parked" (dim).
- **FLEET-011** Its value is the fuel in percent: the fill level of its diesel tank, else its battery, else its
  methane tank; red under 15 %, amber under 30 %, else green; "--" (dim) without one. The bar shows the same.
- **FLEET-012** From 20 % damage the middle text is "<status>, damage <n>%", red from 50 %, amber from 30 %.
- **FLEET-013** Rows are sorted: a helper low on fuel, other helpers, then vehicles low on fuel or 50 % damaged, then
  vehicles in use or with the engine on, then parked ones.

## The top panel and the alerts
- **FLEET-020** The big number is the helpers working (accent when there are any), labeled "HELPERS WORKING"; the
  cells are Vehicles, "In use" (helpers and players driving), "Low fuel" (under 15 %, red when any), "Need repair"
  (30 % damage or more, amber when any) and Leased; the heads are VEHICLE, STATUS and FUEL.
- **FLEET-021** Alerts: a helper under 15 % fuel, "<vehicle>: fuel <n>%" (a helper stops when the tank is empty), and
  a vehicle with 70 % damage or more, "<vehicle>: damage <n>%".
