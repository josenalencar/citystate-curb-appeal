# Curb Appeal

A content mod for [Citystate Metropolis](https://store.steampowered.com/app/2828020/) that makes homes look cared for. Gardens, porches, patios, pools and courtyards appear on residential lots, and what a lot gets depends on its income level.

![The 25 props, rendered by the game](docs/images/catalogue.jpg)

## What it adds

**Twenty-five residential lot props.** You don't place them: the game puts them on residential lots by itself, the same way it furnishes school and industrial lots. A wealthier home gets fancier things.

| | Low income | Middle income | High income |
|---|---|---|---|
| Houses | front flower bed, mailbox garden, porch rockers, raised vegetable beds, flagpole garden, picket fence with roses | adds a lamp post with planters, fire pit with Adirondack chairs, patio pergola with dining set and grill, gazebo, hot tub deck | adds a tiered garden fountain, backyard pool with loungers, topiary pair; no vegetable beds or picket fence |
| Apartments | grilling station, bike racks, community garden, courtyard trees with benches | adds a courtyard fire lounge under string lights, dog park | adds a resort pool with cabanas; no community garden |
| Balconies | flower boxes | adds a bistro set | same as middle |
| Roofs | roof garden | adds a roof terrace with loungers | same as middle |

House props go only on houses and apartment props only on apartment buildings, using the game's own house flag. Mailboxes, lamp posts and topiaries can also stand on the sidewalk in front of a house.

The choice follows what US homes show off at each price point. Planters, a mailbox bed and porch chairs are the classic low-cost curb appeal. Fire pits, pergolas and hot tubs make up the middle-class backyard. Fountains, pools and clipped topiaries mark the high end. Apartment communities compete with courtyards, grilling stations, pools with cabanas, dog parks and rooftop terraces.

The game picks each lot's props at random from everything allowed there, so these mix with its own playground and recreation props. A city shows them the next time it loads.

### Getting middle and high-income homes

You don't need a mod for this. The game's lot designer (the zoning tool) has a toggle for each wealth class on residential lots. Turn off low income and only middle or high-income homes will build there, as long as the land value and demand for that class are high enough.

## In a real city

These are screenshots from a city that loaded with the mod. Nobody placed anything: the game furnished the lots itself. After one load, the city had 205 of these props across 23 of the 25 kinds.

![A fire pit with Adirondack chairs behind a house](docs/images/city_fire_pit_circle.jpg)

![A courtyard fire lounge under string lights](docs/images/city_courtyard_fire_lounge.jpg)

![A hot tub deck, and a mailbox garden at the kerb](docs/images/city_hot_tub_deck.jpg)

![A resort pool with a cabana beside an apartment building](docs/images/city_resort_pool.jpg)

![A roof terrace and roof gardens on an apartment roof](docs/images/city_roof_terrace.jpg)

![A pair of topiaries in front of a high-income home](docs/images/city_topiary_pair.jpg)

## Install

- **Steam Workshop:** subscribe to [Curb Appeal](https://steamcommunity.com/sharedfiles/filedetails/?id=3858330635).
- **From source:** build it with `tools/build.sh` (below); it writes the mod straight into the game's `Mods` folder.

## Build from source

The repository contains the item definitions, the Blender generator and a build script. It does not contain the game's textures: the build exports the prop atlas from your own copy of the game.

Requirements: the game, [Blender](https://www.blender.org/) 4.x or later (5.x tested), Python 3 and bash (on Windows, use Git Bash).

```bash
GAME="/path/to/Citystate Metropolis(.exe)" \
BLENDER=/path/to/blender \
MODS="/path/to/the/game's/Mods" \
bash tools/build.sh
```

The script runs these steps:

1. Copy `mod/` into `Mods/CurbAppeal`.
2. Export the game's prop atlas with `-modtemplate`, using the temporary item in `tools/templates/`.
3. `tools/blender/props.py` builds the props at real size and snaps their flat colours onto texels of the atlas. `tools/blender/base.py` holds the mesh helpers, shared with [Industrial Campus](https://github.com/josenalencar/citystate-industrial-campus).
4. Build the packages with `-modbuild` and check them with `-modcheck`.

To render previews, run the game with `-modpreview "<Mods>/CurbAppeal"`.

## Layout

| Path | What |
|---|---|
| `mod/mod.json`, `mod/preview.png` | mod manifest and Workshop picture |
| `mod/Source/*.json` | the 25 prop items: income levels (`estates` LC, MC, UC), spots and the house flag |
| `tools/build.sh` | full rebuild with the game's tools |
| `tools/blender/` | `props.py` (the props) and `base.py` (mesh helpers) |
| `tools/templates/` | temporary item used only to export the prop atlas |
| `docs/images/` | screenshots and preview sheets |

## License

The code and the item definitions are under the MIT license (see `LICENSE`). Citystate Metropolis and its textures belong to their owners. They are not in this repository, and the build reads them from your own installation.
