# Prices (PRICE)
Where a product sells best and for how much, the price board a storage screen can switch to, and the board that
says when to sell what the farm's silos hold.

## The best price
- **PRICE-001** Selling points are the map's unloading stations that sell, take fill types, give a price and belong
  to a building that is neither a production nor an animal pen (not the farm's own bakery or barn).
- **PRICE-002** A product's best price is the highest price above 0 per liter that a selling point accepting it pays,
  with the station's name (else its building's). Nobody buying it means no price. The selling points and prices are
  read at most every 10 seconds, once for all monitors.
- **PRICE-003** A product's trend is the change of the game's seasonal price factor from this month to the next, in
  percent: from +0.5 it is rising ("+10%" in green), from -0.5 falling ("-20%" in red), else "0%" (dim); without a
  seasonal curve there is no trend.

## The price board
- **PRICE-010** With "Screen shows: Prices" a screen with products gives each its best price, where, its trend and its
  worth (amount times price), and lists them most valuable first; products nobody buys come last.
- **PRICE-011** The top panel: "STOCK VALUE" big in green, "MOST VALUABLE" ("<product>  <worth>"), "BEST MARKET" (the
  station where the stock is worth the most, accent) and "NEXT MONTH" ("<n> rising  <m> falling", green when as many
  rise as fall or more, else amber).
- **PRICE-012** In one column the heads are PRODUCT, "BEST PRICE AT", "PER 1000 L", TREND and VALUE, each row with its
  icon, name, station (accent; "nobody buys it" dim), price per 1000 l, trend and worth ("--" when nobody buys it).
  In two or three columns each row shows the product, its price per 1000 l and its trend.
- **PRICE-013** The price board only applies to a screen with products: a screen without any, a board and the money
  screen stay as they are.

## When to sell
- **PRICE-020** "When to sell" lists every product in the farm's silos that sells somewhere, with its best month
  within a year on the game's seasonal curve (this month included).
- **PRICE-021** A product whose best month is now, or less than 1 % better, says "Sell now: the best month" (green)
  with its worth now; a later best month says "Best next month: +<n>%" or "Best in <m> months: +<n>%" (accent) with
  "+<how much more it is worth then>"; a product without a seasonal curve says "No seasonal prices" (dim) with its
  worth now.
- **PRICE-022** Sell-now products come first (most valuable first), then those better later (the biggest gain first),
  then those without a curve.
- **PRICE-023** The top panel: "STOCK VALUE" (worth now) big, "At the best months", "More if you wait" ("+<gain>",
  accent when there is a gain), "Sell now", "Better later" (amber when any) and Products; the heads are PRODUCT, "BEST
  TIME" and GAIN.
