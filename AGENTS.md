# Metal sheet: notes for AI agents

One adjustable flat piece of metal. It works on its own for plates, and it is the base that other models bend. It's made for Blender only, with geometry nodes. `README.md` explains every setting to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Metal sheet.blend` | The adjustable model. The node group is called `Metal sheet` |
| `asset.json` | The version. It needs no other repositories. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Metal sheet.blend", link=False) as (src, dst):
    dst.node_groups = ["Metal sheet"]
group = dst.node_groups[0]
obj = bpy.data.objects.new("My piece", bpy.data.meshes.new("My piece"))
bpy.context.scene.collection.objects.link(obj)
mod = obj.modifiers.new("Metal sheet", "NODES")
mod.node_group = group
ids = {s.name: s.identifier for s in group.interface.items_tree
       if s.item_type == "SOCKET" and s.in_out == "INPUT"}
settings = {"Length": 0.16, "Width": 0.11, "Holes": 3, "Hole rows": 2}
for name, value in settings.items():
    getattr(mod.properties.inputs, ids[name]).value = value
```

- Set values through `modifier.properties.inputs`, as above. In Blender 5.3 the older `modifier["Socket_2"]` way fails.
- Find inputs by name, not number. The numbers can change between versions.
- Units are metres, and angles are radians.

## What to rely on

- **Origin:** the middle of the sheet. The underside is at Z = 0. Length runs along X, from End 1 at -X to End 2 at +X.
- **Materials:** one slot, `Metal`. The files hold plain placeholders on purpose. The shape never includes a finish. [Forged iron](https://github.com/StoryUniverseStudio/forged-iron) is made to go with it.
- **UVs:** `UVMap`, where 1 unit is 1 metre.
- **Detail levels:** Hero, Standard and Background share the same names, sizes and origins, so they can be swapped.
- **Attributes:** `wear` for rubbed edges and `cavity` for rust pits, both on points.
- **[Metal strap](https://github.com/StoryUniverseStudio/metal-strap) is this sheet, bent,** and hinges and handles are built from that. They link to it, so look at them after a change here.
- **To bend a sheet in your own node group,** nest this one and move its points. Set Flap to how much is past each bend and Fold to the length of the bend, so there are edges to bend at every detail level. Height above the inside face is Z.
- **Two hidden inputs,** Roll length and Shift, are for models that curl or bend the sheet. They don't show in the modifier.
- **Keep holes at least their own width from the outline.** One that touches it can tear the surface.
- **The keyhole** goes through the same code as round holes. Its distance to the edge is worked out in `kd`, so another shape of hole only needs its own distance and direction.
- **[Metal lock](https://github.com/StoryUniverseStudio/metal-lock) and [Metal key](https://github.com/StoryUniverseStudio/metal-key)** also use this sheet, so look at them after a change.
- **Background has no holes,** and rust pits only show at Hero.

## Change it

The script is `metal-sheet/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Look at it close up and from a few metres away, at all three detail levels.
