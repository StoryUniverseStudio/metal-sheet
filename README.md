# Metal sheet

One adjustable piece of flat metal for Blender. Use it as it is for plates and brackets, or as the starting point for other metalwork.

![Plates with square, rounded, pointed, tapered and leaf outlines, and two that slot together](images/shapes.jpg)

- **Any plate:** square, rounded, pointed, tapered or leaf-shaped, with real holes
- **Made to build on:** [Metal strap](https://github.com/StoryUniverseStudio/metal-strap) is this sheet, bent
- **Real geometry:** hammer marks, worn edges and rust pits are modelled, not painted on
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Metal sheet.blend`, or append the **Metal sheet** object to your scene. Select it and change the settings in its Geometry Nodes modifier.
2. **For a common size,** use the settings under [Common sizes](#common-sizes).
3. Replace the placeholder **Metal** material with [Forged iron](https://github.com/StoryUniverseStudio/forged-iron), which is what the pictures here show, or with your own.

The sheet lies flat with its underside at Z = 0. The origin is in the middle. Made and tested in Blender 5.3. Older versions haven't been tested.

## Settings

![Plates with a slot, a keyhole and nail holes](images/slots.jpg)

| Setting | What it does |
|---|---|
| Length, Width, Thickness | The size |
| Edge radius | How rounded the edges are |
| End 1, End 2 | Square, Rounded, Pointed, Leaf, Oval or Shield. An oval uses the whole half of the sheet |
| Tip length | The size of pointed, leaf and shield ends |
| Taper | How much narrower it gets towards End 2 |
| Holes, Hole rows | How many along the sheet, and how many side by side |
| Hole size, Hole margin | Diameter, and the distance from an end to the first hole |
| Tabs, Tab length | Cuts End 1 into strips and leaves out every second one |
| Other half | Keeps the strips the first half leaves out, so two sheets slot together |
| Keyhole | Cuts a keyhole, with its slot pointing towards End 1 |
| Keyhole position, width and height, Slot width | Its place along the sheet, and its size |
| Opening | Cuts a slot with rounded corners, for a hasp or latch |
| Opening position, length and width | Its place along the sheet, and its size |
| Flap, Fold, Holes per flap | For models that bend the sheet. Leave at 0 for a flat one |
| Seed | A different one for each number |
| Unevenness, Hammer marks, Edge wear | From machine-made to hand-forged |
| Pitting | Small rust pits. Hero only |
| Metal | The material |
| Detail | Hero, Standard or Background |

![Square, shield and oval plates with keyholes](images/keyholes.jpg)

Keep holes at least their own width away from the edge of the sheet. A hole that touches the outline can leave a small tear.

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "plate-160-x-110:Hero"
```

| Piece | Thickness | Holes |
|---|---|---|
| Plate 160 x 110 | 2 mm | 6 |
| Plate 300 x 200 | 3 mm | 8 |
| Rounded plate 150 x 70 | 2 mm | 2 |
| Tapered plate 200 x 80 | 2 mm | 4 |
| Keyhole plate 100 x 90 | 2 mm | 4, and a keyhole |
| Blank sheet 600 x 300 | 2 mm | None |

Names, sizes and origins match at every level, so you can swap one level for another.

## Detail levels

![Hero on the left, Standard in the middle, Background on the right, with no holes](images/detail-levels.jpg)

| Level | Faces on Plate 160 x 110 |
||---|---|
| Hero | About 47,600 |
| Standard | About 3,200 |
| Background | 30 |

![Close-up at Hero detail](images/close-up.jpg)

## Using your own metal

- The UV map is called `UVMap`. One UV unit is 1 metre.
- Two point attributes, from 0 to 1, are there for your material to use: `wear` for rubbed edges and `cavity` for rust pits.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included. The pictures use [Forged iron](https://github.com/StoryUniverseStudio/forged-iron), made from the textures below with its colours adjusted.

All textures were made by [ambientCG](https://ambientcg.com/) and released under CC0. No credit is required, but they deserve it.

| Used for | Texture | Original | Also listed at | Download used |
|---|---|---|---|---|
| Iron, in the pictures | Metal 021 | [ambientCG](https://ambientcg.com/a/Metal021) | [CC0 Textures](https://cc0-textures.com/t/cc0t-metal-021) | [8K JPG](https://ambientcg.com/get?file=Metal021_8K-JPG.zip) |

See [ambientCG's licence page](https://docs.ambientcg.com/license/) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, chose the textures, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are ambientCG's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.3.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.2.2:** adds tags and a thumbnail to asset.json. The Blender files are the same
- **1.2.1:** adds asset.json, which lists the version and what this needs
- **1.2.0:** adds a slot, called Opening. Existing sheets look the same
- **1.1.0:** adds keyholes, and Oval and Shield ends
- **1.0.0:** first version
