# Coop's cook-off

Experiments for the game engine Omnigei, written as recipes: small text files with numbers, colours and names. This pack has menus that change a whole game with one command, and menus that mix a world from several packs. They use the materials here and the [default recipes](https://github.com/disturbing/omnigei-default-recipes). No photograph and no scan is in the materials. The three people in the menus People and Night Ferry are made from open data: head shapes that were computed from scans, and skin colours from photographs, see [SOURCES.md](SOURCES.md).

**The engine isn't public yet. So you can read these recipes now, but you can't run them yet.** The commands below are those of the engine.

## One game, five menus

![The same yard four times: as it is with a courier in orange, as a test hall with a white mannequin on planks, in violet with hull panels and neon, and in a flower meadow with a courier in green](pictures/readme/yard.jpg)

The game in [game/](game/) is a practice yard: run, jump, climb, and swim to the island behind the ring. A menu changes who runs, what everything is made of, and the light. **The game itself never changes.** The same keys lead to the same place with each menu, tick by tick, and [check_menus.py](game/check_menus.py) plays it to prove that.

| | Who runs | Made of | Light |
| --- | --- | --- | --- |
| The game's own | A courier in orange | Grey panels with a grid | A clear morning |
| [Workshop](menus/yard_workshop.json) | A mannequin | Planks, clean plaster, brick and slate, all realistic | The same |
| [People](menus/yard_people.json) | Mara in everyday clothes, or Tomas | The same as the workshop | The same |
| [Neon](menus/yard_neon.json) | The courier in magenta | Hull panels, plated rock, glowing cracks, wet asphalt | Violet and ice blue, with a magenta edge |
| [Night Ferry](menus/night_ferry.json) | Ixa, a courier of the dark elves | Hull panels, plated rock, glowing cracks, wet asphalt | Dusk: pink light, ink blue shade and a thin cyan edge |
| [Picture book](menus/yard_picture_book.json) | The courier in moss green | A flower meadow, painted brick and planks | Warm and soft |

![Mara in a green jumper, jeans and yellow boots and Tomas in a brown jacket and jeans, both from the front in the workshop, and Mara running between two boxes, from behind](pictures/readme/person.jpg)

The engine's tools made Mara and Tomas from numbers for a head, a body and clothes, and baked each into an ordinary model on the joints of the game's own runner. So they run, climb and swim with the same clips. Hold Q or E to look at them from the front. `omnigei order use tomas` lets him run: that is a [menu of the yard's own](game/menu/menus/tomas.json), which is like People and gives [one role](game/menu/casts/tomas.json) to somebody else.

![Ixa with violet skin, white and magenta hair and a white jacket in the yard at dusk, once from the front and once running between two boxes, from behind](pictures/readme/ferry.jpg)

Night Ferry is a menu with a story: the crew of the last boat out of a neon port. Ixa is the first of them. [Her recipe](people/ixa.json) is here with her [kind](kinds/dark_elf_ixa.json), [clothes](clothes/roof_courier.json) and [hair](hair/long_tail.json). The look [arcade](looks/arcade.json) says in words and numbers how such a hero is drawn at night between lamps. **The lamps of a look don't reach a game yet, so the yard shows dusk.** That is the look [ferry_dusk](looks/ferry_dusk.json).

One menu is on at a time, and two menus never merge. Night Ferry borrows the surfaces of this pack, as Neon does, but it has its own hero and its own light.

```sh
cd game
omnigei order use cookoff:yard_neon
omnigei dev
```

Another `omnigei order use` changes the menu again, also while the game runs. `omnigei order use none` gives the game its own files back. The orange edges stay in every menu, because they say where hands can hold.

A menu for the yard is three small files. The menu names a look and a cast, the [look](looks/neon_dusk.json) says how it is drawn, and the [cast](casts/yard_neon.json) says who or what plays each role:

```json
{"roles": {"runner": {"model": "night_courier"}, "floor": {"material": "scifi/neon_asphalt"}}}
```

## Two worlds

![Left a mining world of red rock with steel plates and glowing cracks, right a storybook forest below real mountains](pictures/readme/menus.jpg)

A menu can also take a world from any pack and swap what lies on its grounds.

| | Begins with | Swaps |
| --- | --- | --- |
| [Mining world](menus/mining_world.json) | The realistic red rocks | Cliffs, red soil, roads and yards, all sci-fi |
| [Real rock storybook](menus/real_rock_storybook.json) | The painted peaks | Cliffs, pebbles, sand, snow and tracks, all realistic. The rock has moss in the greens of the meadow. Trees and meadows stay painted |

## Seven materials

![Glowing cracks, hull panels, neon asphalt and plated rock, each from above, on a ball and as a wide ground](pictures/readme/scifi.jpg)

| | |
| --- | --- |
| [Plated rock](materials/scifi/plated_rock.json) | Red rock with a few large steel boxes bolted on: a painted frame, ribs and rust |
| [Glowing cracks](materials/scifi/glowing_cracks.json) | A dark crust with melt in its cracks. The colour is bright, but it gives no light, so it goes dark at night. |
| [Hull panels](materials/scifi/hull_panels.json) | Painted plates with seams, bolts, worn edges and lamps, which give no light either |
| [Neon asphalt](materials/scifi/neon_asphalt.json) | Dark asphalt with a few puddles. The neon in them is painted, not a mirror of real signs. |
| [Green rock](materials/storybook/green_rock.json) | Real rock with bright moss, so that it fits painted grass |
| [Track](materials/storybook/track.json) | Warm gravel for a storybook road |
| [Clean plaster](materials/workshop/clean_plaster.json) | A light wall for the workshop, with few cracks |

![Green rock and track, each from above, on a ball and as a wide ground](pictures/readme/storybook.jpg)

The first four have a [family](families/) here, which is the recipe for its kind. The other three change numbers and colours of the default recipes. The first lines of a family name the numbers and colours that you can change.

## Try it

```sh
git clone https://github.com/disturbing/coops-cookoff && cd coops-cookoff
omnigei order test
omnigei order real_rock_storybook ../storybook
```

The mining world also needs the engine's trees and stones, since no recipe makes those yet: `omnigei order mining_world ../mining --art FOLDER`.

The game looks for the engine in a folder `omnigei` beside this one. If yours is elsewhere, change `"engine"` in [game/omnigei.json](game/omnigei.json).

## Make your own

Make a pack, use this one, and change a number. This is `materials/bare_rock.json`, with fewer plates and more rust:

```json
{"like": "cookoff:scifi/plated_rock", "set": {"plates": 20, "rust": 220}}
```

A menu of yours can be like one of these too, and swap only one thing:

```json
{"like": "cookoff:mining_world", "swap": {"materials": {"cliff": "bare_rock"}}}
```

## What is still missing

- **The lamps of a look don't reach a game.** Without them nobody can read a face in the yard at night, so Night Ferry plays at dusk.
- **People are baked by hand.** A menu can take a person as a finished model, as here. It can't bake one from its recipe yet, and strands of hair and pores of skin are only in the engine's study so far.
- **The sky and the island** look the same in every menu, since they are part of the game's own picture. So there is a pale day behind the ring, also at the dusk of Night Ferry.
- **The game is silent.** The sounds of the original aren't in here, see [SOURCES.md](SOURCES.md).

## License

[MIT](LICENSE). Use the recipes for anything, also in games that you sell. [SOURCES.md](SOURCES.md) says where the things in the pictures are from.
