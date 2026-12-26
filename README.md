# Coop's cook-off

Experiments for the game engine Omnigei, written as recipes: small text files with numbers, colours and names. This pack has six materials, and two menus that mix them with the [default recipes](https://github.com/disturbing/omnigei-default-recipes). No photograph and no scan is in here.

**The engine isn't public yet. So you can read these recipes now, but you can't run them yet.** The commands below are those of the engine.

![Left a mining world of red rock with steel plates and glowing cracks, right a storybook forest below real mountains](pictures/readme/menus.jpg)

## Two menus

A menu takes a world from any pack and swaps what lies on its grounds.

| | Begins with | Swaps |
| --- | --- | --- |
| [Mining world](menus/mining_world.json) | The realistic red rocks | Cliffs, red soil, roads and yards, all sci-fi |
| [Real rock storybook](menus/real_rock_storybook.json) | The painted peaks | Cliffs, pebbles, sand, snow and tracks, all realistic. The rock has moss in the greens of the meadow. Trees and meadows stay painted |

## Six materials

![Glowing cracks, hull panels, neon asphalt and plated rock, each from above, on a ball and as a wide ground](pictures/readme/scifi.jpg)

| | |
| --- | --- |
| [Plated rock](materials/scifi/plated_rock.json) | Red rock with a few large steel boxes bolted on: a painted frame, ribs and rust |
| [Glowing cracks](materials/scifi/glowing_cracks.json) | A dark crust with melt in its cracks. The colour is bright, but it gives no light, so it goes dark at night. |
| [Hull panels](materials/scifi/hull_panels.json) | Painted plates with seams, bolts, worn edges and lamps, which give no light either |
| [Neon asphalt](materials/scifi/neon_asphalt.json) | Dark asphalt with a few puddles. The neon in them is painted, not a mirror of real signs. |
| [Green rock](materials/storybook/green_rock.json) | Real rock with bright moss, so that it fits painted grass |
| [Track](materials/storybook/track.json) | Warm gravel for a storybook road |

![Green rock and track, each from above, on a ball and as a wide ground](pictures/readme/storybook.jpg)

The first four have a [family](families/) here, which is the recipe for its kind. The other two change numbers and colours of the default recipes. The first lines of a family name the numbers and colours that you can change.

## Try it

```sh
git clone https://github.com/disturbing/coops-cookoff && cd coops-cookoff
omnigei pack test
omnigei pack cook real_rock_storybook ../storybook
```

The mining world also needs the engine's trees and stones, since no recipe makes those yet: `omnigei pack cook mining_world ../mining --art FOLDER`.

## Make your own

Make a pack, use this one, and change a number. This is `materials/bare_rock.json`, with fewer plates and more rust:

```json
{"like": "cookoff:scifi/plated_rock", "set": {"plates": 20, "rust": 220}}
```

A menu of yours can be like one of these too, and swap only one thing:

```json
{"like": "cookoff:mining_world", "swap": {"materials": {"cliff": "bare_rock"}}}
```

## License

[MIT](LICENSE). Use the recipes for anything, also in games that you sell. [SOURCES.md](SOURCES.md) says where the things in the pictures are from.
