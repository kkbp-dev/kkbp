# The Body Without Clothes key undoes what clothes do to the body

The Body Pass is captured with the starting Outfit on. Mods can reshape the body under clothes: Pushup, in KK and KKS, rewrites the bust sliders (`shapeValueBody[4..13]`) and the bust softness and weight while the top or bra is on and that Outfit has Pushup enabled. So the body the bundle carries is the clothed one, and a Character undressed in Blender keeps the bra's shape.

Pushup changes only bones, never the body mesh, and it recalculates from a Harmony postfix on `ChaControl.SetClothesState`: when neither the top nor the bra is worn it puts the Card's own values back. So the KK and KKS adapter:

- At the end of the Body Pass, reads every Body Pass mesh as Unity skins it (`BakeMesh`), takes every clothes slot off (`SetClothesStateAll(3)`), lets the Character settle as it did before the Body Pass, and reads them again (`BareBody.cs`).
- Writes the difference as the shape key `Body Without Clothes`, expression category `body` (Schema Version 1.5), on each mesh it moves. A vertex that moves less than 0.1 mm counts as still, which keeps two settles' physics differences out of the key; a mesh nothing moves gets no key, so a Character without Pushup gets none.
- Puts the clothes states back, set first and then applied (`UpdateClothesStateAll`) so the slots the game ties together (top and bottom, bra and shorts) can't change each other, and settles again before the Outfit Passes. `Restore` puts them back too if the export fails in between.

The adapter never names Pushup: any mod that reshapes the body for clothes through the clothes states is undone the same way. SVS has no such mod, so its adapter writes no key.

The importer imports the key at 0. The SFW Hook removes it. The Rigify Hook drives it from a body board: a panel like the face board, beside the chest and following the upper chest, in the NSFW bone collection, so it shows with the NSFW bones. Its "Shape without clothes" slider drives the key from 0 to 1.

A second slider, "Show hidden skin", does what the key can't: it shows the skin the shown Outfit's alpha mask hides. Past its halfway point it takes Force visibility from the game's value (2: the mask's red channel decides) to 0 (the mask is ignored), on Body's skin material (Material Role `body`) and on the outline the Outlines Hook made from it, which reads the same mask. It switches rather than blends, because 1 is the mask of a partly dressed clothes state. The materials read Force visibility from a property on Body (`templates.read_from_objects`, as the gag eyes do), which the slider drives: a driver on a material would re-evaluate it every frame the slider is animated. The slider is there only when the material's shader reads Force visibility: Principled ignores the alpha mask, so it hides no skin.

The board has each slider that has something to drive, so a Character without the key still gets it with "Show hidden skin" alone. In SFW mode there is no board.

## Considered Options

- **Undo Pushup by name** (its controller's `BaseData`, or its config): ties the exporter to one mod's internals. Rejected for taking the clothes off, which the mod itself answers.
- **Read the undressed body with the recorded Body Pass poses**, as the Body Pass meshes are: the Rig records the body skeleton once, so the bust bones Pushup moves would be the clothed ones. Rejected; both shapes are read live, after the same settle, so only what the clothes changed differs.
- **A second skeleton for the bare body**: the bust bones, the Rigify breast controls and the breast physics stay where the clothed body had them. Moving them with the key would need bone poses that change with a shape key. Left out.
- **A plain shape key with no board**: the user asked for it on the Rigify rig, beside the NSFW controls.
- **An export option**: the key costs one more settle, and a Character the clothes don't reshape gets none. Left out.

## Consequences

- Characters need re-exporting to get the key.
- The key alone leaves the skin under the clothes hidden: a shape key can't switch a texture. The board's "Show hidden skin" slider shows it.
- KKABMX's per-Outfit bone changes stay in the body: they aren't clothes states.
- An Outfit Pass other than the starting one can have other Pushup values; the key is the starting Outfit's.
- An export takes one more settle in the Body Pass (two seconds with physics), and two when the clothes go back.
