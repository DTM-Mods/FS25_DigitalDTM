# Storages (STORE)
Which storages a monitor can show, which one it shows, and what is in it. Every player's game finds the same one;
a monitor looks as the farm that owns it (see FARM-020).

## The entries nearby
- **STORE-001** There is one entry per building that stores something: a silo (`spec_silo.storages`), a silo
  extension, an animal pen, a production, a bunker silo, a bale or pallet shed and a manure heap. It is named after
  the building ("Storage" when the building has no name). The monitor itself is never an entry.
- **STORE-002** Only storages the farm may see are taken: owned by the farm, by nobody, or open to everyone
  (`AccessHandler.EVERYONE`); another farm's storage is left out. Bunker silos, sheds, animal pens (a pen's own
  storage too, even when it is open to everyone) and their food count only when the farm owns the building.
- **STORE-003** The distance is measured on the ground (x and z) from the monitor to the building or to the nearest
  of its storages. Only entries within the model's search radius (40 m) are offered, nearest first; entries less
  than 1 cm apart are sorted by name.
- **STORE-004** Storages of other mods' buildings are found through the map's loading stations (their source
  storages) and unloading stations (their target storages), selling points excepted. Such an entry is named after
  the station's building, else the station, else "Storage". A storage already in an entry is not listed again.
- **STORE-005** An entry's kind: a production when the building has a production point; else an animal pen when the
  farm's building has animals or a husbandry; else a bunker silo (one or a row of them); else a shed; else a manure
  heap; else a silo.
- **STORE-006** All the farm's beehives and honey pallet spots form one entry "Beehives", as near as the nearest of
  them; other farms' hives are left out.
- **STORE-007** A production's products carry roles: its inputs IN, its outputs OUT, a product that is both IN/OUT.

## The one shown
- **STORE-010** Without a pick the monitor shows the nearest entry, never a screen of the whole farm; with no entry
  nearby it shows nothing.
- **STORE-011** A pick remembers where the building stands (x and z). The entry nearest that spot, within 5 m, is
  shown, so a pick stays when something nearer is built; when the picked building is gone, the nearest is shown.
- **STORE-012** With "connected" on, a building shows its own storages plus every storage that shares a loading or
  unloading station with them (that the farm may see), titled "<name> + <n> connected".
- **STORE-013** When the entry shown changes, the list starts again at page 1.

## Productions from the game's list
- **STORE-020** When the game has a production chain manager, the farm's productions are its list for the farm first,
  in its order (this is where Pumps N' Hoses biogas plants are), then the productions the building walk found that
  the list lacks, except parts of a biogas plant (`isSandboxPlaceable()` is true), which the game merged into one in
  the list.
- **STORE-021** A production of the list that the walk did not find gets its own entry, kind production, named after
  the production point (else its building), with the roles of its inputs and outputs.
- **STORE-022** Without a manager the productions are the ones the walk found. A building without
  `isSandboxPlaceable` is never a biogas part.

## What is in it
- **STORE-030** A storage whose `capacity` equals every per-product capacity (within 0.5 l) and holds no more than it
  (plus 1 l) shares that one capacity: it counts once. Any other storage adds up the capacities of the products in it
  (1 l or more), so 13 empty kinds of grass don't make every percent tiny.
- **STORE-031** Products under 1 l are not listed, except a production's products, which are always listed; an
  input under 1 l is marked missing.
- **STORE-032** Products are listed biggest amount first; amounts within 0.5 l of each other by name. The amounts
  of one product in several storages add up.
- **STORE-033** A percent is the whole percent of the capacity, rounded; anything above 0 and under 1 % shows 1 %,
  anything short of full shows at most 99 %, and without a capacity it is 0 %.
- **STORE-034** A bale or pallet shed counts per product the sample's fill level times the number of objects of each
  group, and the number of bales or pallets.
- **STORE-035** A bunker silo shows its input (chaff) while filling and its output (silage) once closed, fermented or
  being emptied, with its fill level.
- **STORE-036** A manure heap that is not a storage shows its one product with the heap's capacity (its `capacity`,
  else `getCapacity`).
- **STORE-037** An animal pen's food (`spec_husbandryFood` fill levels) is part of its contents, with the food
  capacity shared.
- **STORE-038** "All silos of my farm" holds every storage of the farm's silos and silo extensions (not productions,
  pens or other buildings), wherever they stand.
- **STORE-039** Every product has its own color: a fixed one for the game's fill types (wheat 0.93 / 0.76 / 0.33),
  any other one of 12 colors picked by its name, the same every time.
