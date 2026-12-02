# Size, height and collisions (MOUNT)
How a monitor is resized, how high a raised mount hangs, and its collisions at every size. The sizes each model
offers are in models.md (MODEL-010, MODEL-011).

## Size
- **MOUNT-001** The screen sizes are 0.8, 1.2, 1.6, 2.0, 2.4, 3.0, 3.6, 4.2, 4.8, 6.0, 7.2, 8.4, 9.6 and 12.0 m wide; a
  model offers those up to its largest width (never less than the width it is bought at), each as "<w> m wide, <h> m
  high" (the height is the width over 1.6). A size outside them is taken as the nearest end.
- **MOUNT-002** A new monitor has the size it is bought at. A model without a mount node can't be resized and has no
  size entry in its menu.
- **MOUNT-003** A free-standing model grows from the ground, posts and all, the same in every direction; a raised
  mount grows upwards from its bottom edge and keeps its depth. The size text says so ("It grows from the ground." or
  "It grows upwards from its bottom edge.").
- **MOUNT-004** The text on the screen grows with the size (a screen twice as wide has text twice as big); the bars
  keep their place on the screen node, which grows with the mount (see MODEL-021); the reading distance grows when
  the screen is bigger than bought (see DISP-081).
- **MOUNT-005** A resized or raised monitor looks right in the game: the screen, frame, posts or bracket scale
  together, and a silo mount's bracket stays against the silo wall. [manual]

## Height
- **MOUNT-010** A raised mount's bottom edge can be 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 7.0,
  8.0, 10.0 or 12.0 m above the ground; the height it is bought at is marked "(as bought)". A height outside them is
  taken as the nearest end.
- **MOUNT-011** A free-standing model has no height: no entry in the menu, and a height set for it changes nothing.

## Collisions
- **MOUNT-020** Every model has a collision per size; only the one of the size set is on, the others off. They are
  switched only once the monitor is placed in the game's physics; until then all are on.
- **MOUNT-021** A raised mount's collisions move up and down with its height, and the one that is on is made again
  where it is now.
- **MOUNT-022** Every size's collision counts as a part of the monitor that construction mode can select, so the
  monitor can be selected (to move or sell it) at any size; one the game did not collect is added.
