# The screen (DISP)
How the screen is drawn on each player's game: the header, the product list and its pages, icons and bars, the
themes and brightness, and when a monitor is drawn at all. Text is drawn every frame with `renderText3D`; bars and
icons are copies of the model's hidden templates. Screen positions are in design units: 1.6 wide, 1 high.

## Header
- **DISP-001** The header shows the monitor's own title, else the title of the entry shown, else "Searching for a
  storage...", in capitals, bold, at size 0.050, in the theme's header text color; a title too wide for 1.20 (1.08
  during a slideshow) is shortened with "..".
- **DISP-002** The in-game time shows top right as "HH:MM" in the header accent color.
- **DISP-003** During a slideshow of two or more screens the header shows "<current>/<count>" left of the clock and a
  thin bar under the header that fills up to the next screen.

## Instead of a list
- **DISP-010** With no entry nearby the screen says "No storage nearby"; with an entry not read yet, "Reading...".
- **DISP-011** An empty list says "Empty" (beehives, money and the farm's boards say their own, see KIND-041,
  KIND-051, FARM-012).

## The product list
- **DISP-020** The list fits everything on one page: 1 to 9 products in one column, 10 to 22 in two, 23 to 42 in
  three. Beyond 42 it pages, 42 per page in three columns. Rows are at most 0.072 high; the text is the row height
  times 0.62 and never smaller than 0.018.
- **DISP-021** One column: heads PRODUCT, FILL, AMOUNT and "%"; per row the product's icon (or a square in its
  color), its name, an IN, OUT or IN/OUT tag for a production's products (IN in the input color, the others in the
  output color), a fill bar, the amount and the percent.
- **DISP-022** Two or three columns: heads PRODUCT, AMOUNT and "%" over each column, a thin line between the columns,
  a thin fill bar under each row, and a stripe in the role's color left of a production's products.
- **DISP-023** The fill bar and the percent are of the product's own capacity, else its share of everything stored.
  The percent is in the product's color, the amount of a missing input in red. A shed shows the number of bales or
  pallets ("18x") instead of a percent; a bunker silo shows no percent.
- **DISP-024** A name too long for its place is shortened with ".."; the shortened names are worked out once per
  reading, not every frame.

## Pages
- **DISP-030** With more than one page the pages turn by themselves every 8 seconds, and "PAGE <n>/<count>" shows
  bottom right with a timer bar (accent color; amber while the pages are held, see KEY-011). While an alert is in the
  footer the timer bar is left out. With one page there is neither.
- **DISP-031** When a new reading has fewer pages than the page shown, the list goes back to page 1.

## One product big
- **DISP-040** With exactly one product picked (see SET-034) and that product present, the list's place shows it big:
  its icon, its name in capitals, its amount (a shed: "<n>x"), its percent in the level's color, a bar, its rate with
  "FULL IN" or "EMPTY IN" when it changes (else "FREE <room>"), and "Worth <money> at <station>" when it sells
  somewhere.

## Bars and icons
- **DISP-050** Bars are copies of the model's bar template, placed 4 mm in front of the glass and glowing in their
  color times 0.2 times the brightness factor. Two bars never lie on each other (they would flicker); the copies a
  frame doesn't use are hidden.
- **DISP-051** A product's icon is its HUD image on a copy of the icon template, tinted in the product's color. Each
  time a copy gets another image it gets a new material made from its own; no material is ever kept for later (the
  game frees unused ones). An image that doesn't load is logged once and the product shows its color square from
  then on.

## Looks
- **DISP-060** There are four themes: Night blue, Green, Amber terminal and Daylight, each with its screen texture
  `textures/screen_<night|field|amber|light>.dds` on every glass of the monitor and its own colors. A new monitor in
  Night blue keeps the model's own texture; a texture that doesn't load is logged once for the whole game: not every
  frame, not once more per glass, not again when its theme is picked again.
- **DISP-061** On Daylight the percentages and the icons are in the text color (pale product colors don't read on a
  light screen).
- **DISP-062** The five brightness levels multiply the glow by 0.4, 0.7, 1.0, 1.5 and 2.2: the glass's `lightControl`
  is 0.25 times that, the bars glow with it, and the text is dimmed to 0.45 + 0.55 times it, at most full.
- **DISP-063** A fill level is red from the monitor's nearly full level (default 90 %), amber from 15 below it, green
  under that.
- **DISP-064** In the game the text, bars and icons sit on the panels baked into the screen texture, the bars don't
  flicker, and the screen reads well by day and glows at night at every brightness level. [manual]

## Numbers
- **DISP-070** Amounts use the game's volume format (rounded to whole liters), else "1,234,567 l"; money uses the
  game's money format with "-" in front of negative amounts, else "$1,234"; short numbers are "950", "1.2k", "12k"
  and "2.5M".

## When it is drawn
- **DISP-080** Only a player's game draws; a dedicated server draws nothing.
- **DISP-081** A screen face is drawn when the camera is within the model's reading distance (times the size scale
  when the screen is bigger than bought), more than 2 cm in front of that face, and the face isn't behind the
  camera. From behind, a face's text and bars are hidden; a two-sided billboard draws each side with its own bars.
- **DISP-082** At most 8 monitors are drawn at a time, the nearest ones.
- **DISP-083** Text is drawn with the depth test on, which is switched off again after the last monitor; after each
  monitor the text color, alignment and boldness go back to the game's defaults.
- **DISP-084** A monitor reads its storage every second up close, every 2.5 seconds beyond half its reading distance,
  and every 10 seconds when nobody looks at it (so rates and alerts keep going). It looks for storages every 15
  seconds, every 120 seconds when nobody is near, and at once on its first update.
- **DISP-085** An error in a monitor's update or drawing reaches the game's log (it is not caught); on the next frame
  that monitor is switched off with one log line ("monitor switched off after the error above") and the others keep
  working. After an error while drawing, the text state goes back to the game's defaults first.
