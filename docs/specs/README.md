# Specs

What Better Digital Display must do, as numbered requirements. The offline tests in `tests/` name the IDs they
check; `spec_coverage.py` lists the requirements no test covers (DTM-Mods/.github, `ci/README.md`, section "Specs").
Run the tests with `python tests/run_all.py` and the check with `python ../.github/ci/spec_coverage.py --strict`
from the mod's folder; the CI build runs both (`spec-check: strict` in `.github/workflows/build.yml`).

New work starts here: change the spec first, then the code and the tests. A requirement that is dropped is
struck through and stays (`~~**SET-012**~~ Retired in 1.2.0.0, replaced by SET-031.`); its number is never used again.

The texts quoted here are the English ones (`translations/translation_en.xml`); the scripts carry the same English
as their fallback when a text is missing. Colors are named by the theme's color roles: green (`ok`), amber (`warn`),
red (`full`), accent, dim, text, input.

| File | Area | IDs |
|------|------|-----|
| [package.md](package.md) | modDesc.xml, the scripts, the texts and languages | `MOD-` |
| [models.md](models.md) | The seven models in the shop: store data, screen settings, i3d nodes and collisions | `MODEL-` |
| [storages.md](storages.md) | Which storages a monitor can show, which one it shows, and what is in it | `STORE-` |
| [screen.md](screen.md) | Drawing the screen: header, product list, pages, icons, bars, themes, brightness, visibility, errors | `DISP-` |
| [kinds.md](kinds.md) | The top panel of a single building: silo capacity, production, animal pen, bunker silo, shed, beehives, money | `KIND-` |
| [farm.md](farm.md) | The screens of the whole farm: which there are, boards, the owner's farm, all farms, the message board | `FARM-` |
| [fields.md](fields.md) | My fields and the map of my fields | `FIELD-` |
| [weather.md](weather.md) | The weather screen | `WX-` |
| [vehicles.md](vehicles.md) | My vehicles | `FLEET-` |
| [contracts.md](contracts.md) | My contracts and contracts to take | `CONTR-` |
| [productions.md](productions.md) | All my productions, what my productions need, production profit | `PROD-` |
| [pens.md](pens.md) | All my animal pens | `PEN-` |
| [prices.md](prices.md) | Best prices, the price board and when to sell | `PRICE-` |
| [history.md](history.md) | Rates, time left, the history graph and the history the server keeps | `HIST-` |
| [alerts.md](alerts.md) | Alerts on the screen and as game messages, the price alert | `ALERT-` |
| [settings.md](settings.md) | The settings menu, the values, saving and multiplayer sync | `SET-` |
| [mount.md](mount.md) | Screen size, height of raised mounts, collisions | `MOUNT-` |
| [keys.md](keys.md) | Keys in front of a monitor, the activate trigger, the info box | `KEY-` |

Tags at the end of a requirement: `[manual]` only checkable in the game (no test needed), `[todo]` planned, not built.

Written in American English, like everything the player reads (color, center, plow; cover crop, not `catch crop`):
the spec check reports British spellings and terms.
