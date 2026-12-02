# Weather (WX)
The weather board: the weather now, the temperatures, when it changes, the next hours and days, whether the crops
are wet, and the weather alerts. Everything comes from the game's weather and its forecast.

## The weather types
- **WX-001** A weather type is shown by name and color: Sunny (amber), Cloudy (dim), Rain (input color), Snow (text
  color), Fog (dim), Hail (red), and Storm (red) for a twister, storm or thunder. Any other type shows its own name
  with a capital first letter in the text color. A type given by number is looked up in the game's weather type
  manager, else in its list of weather types.

## The top panel
- **WX-010** The big number is the temperature now ("18°", in the player's unit when the game converts it; "--"
  without one), labeled TEMPERATURE, with the weather now as the note in its color.
- **WX-011** The cells: Now (the weather now), Today ("<high>° / <low>°", "--" without), Next ("<weather> in <h> h"
  in its color, the first hour within a day whose weather differs from now; "No change today"), Temperature (Rising,
  Falling or Steady by the game's trend), "Falling now" (Hail in red, else Snow, else Rain, else None in green) and
  Crops ("Wet" in amber while it rains or hails or less than 30 minutes after rain, else "Dry" in green). The heads
  are WHEN and WEATHER.

## The rows
- **WX-020** The rows are the weather in 2, 4, 6, 9 and 12 hours, titled with that hour ("17:00") and "in <h> h",
  then Tomorrow and "In <n> days" for 2 to 4 days at noon, each with its weather in its color.

## Dry hours and alerts
- **WX-030** The dry hours left are 0 while it rains, snows or hails, else the first hour within a day with rain,
  snow, hail or a storm, else 24 (a day or more).
- **WX-031** Alerts: hail now, or a storm, twister or hail as the weather now, is an alert with its name; else, while
  it doesn't rain, a change to rain, snow, hail or a storm within 3 hours is "<weather> in <h> h".
