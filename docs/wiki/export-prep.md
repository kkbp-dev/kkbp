# Export Prep

Export Prep readies a character for another program, such as Unity, VRM, VRChat or Unreal: it renames and simplifies the skeleton for the target and packs the textures into an atlas. It works on the character itself, so any changes you make after it, such as editing the mesh or painting weights, go into the export.

![A character beside its light atlas](images/export-prep/atlas.jpg)

## Importing for export

In the Import Options, set **Import for**, the first option, to **FBX export**. Export Prep's options show below it, as **FBX options**. Set them and import: the character arrives ready to export.

The Rigify rig can't be exported. If you imported with Rigify (the default), import the character again for FBX export. A character imported with the FK armature can still be readied afterwards: select it and click Export Prep at the bottom of the Tools panel. The export buttons show there only for a character they can run on.

Export Prep needs the character's export folder to still be where it was imported from.

## Exporting

Select the character and click **Save FBX file** at the bottom of the Tools panel. It saves the `.fbx` in the export folder's `kkbp_blender_export/`, with the textures embedded, and opens that folder in your file browser. For VRM, use a VRM add-on.

Save FBX file runs the FBX exporter Export Prep put on the character's collection (Collection properties > Exporters). To save somewhere else, change the exporter's path there first.

The FBX holds every outfit, the hidden ones too, on one skeleton: show and hide them in the other program.

![The Export Prep options](images/export-prep/dialog.jpg)

## Options

| Option | Choices |
|---|---|
| Target | VRM, VRChat, Unreal, Koikatsu, No change. Adjusts the skeleton and bone names to suit the target |
| Bones | **Very simple** merges the deform details, the face and the tongue into their parents. **Simple** merges the helper bones only. **No change** keeps every bone |
| Atlas | **Atlas** makes one atlas each for the light, dark and normal textures. **Atlas without the eyes** leaves the eyes their own textures. **Atlas of every texture** includes the detail, alpha and colour masks. **No atlas** (the default) gives each material a plain material with its own textures. **Later** keeps the character's shaders for now (see below) |
| Body mask | **Shown outfit** hides the skin under the shown outfit's clothes in the body's atlas. **None** shows the skin everywhere. **Every outfit** also saves a body atlas for each outfit in `kkbp_blender_export/fbx_textures/`, named `… main.light (Outfit 01).png`, to swap onto the body's material when that outfit is worn |
| Largest atlas | 2048, 4096, 8192 (default) or 16384 px. An atlas that would be larger is split into several; nothing is scaled down |

### What each target does to the skeleton

| Target | Skeleton |
|---|---|
| VRM | The readable bone names (`Hips`, `Spine`, `Left arm`…), with the hips at the top of the body and the legs straight under them, as VRM's humanoid rig expects |
| VRChat | As VRM, with the upper chest merged into the chest, so the neck and shoulders are the chest's own children. The extra bones on the arms and legs are always merged, whatever Bones says: VRChat's IK reads only the next bone of each limb |
| Unreal | The Unreal Mannequin's names and shape: `root` > `pelvis` > `spine_01`…`spine_03` > `neck_01` > `head`, and `pelvis` > `thigh` > `calf` > `foot` > `ball`. Save FBX file calls the armature `Armature` while it saves, because Unreal turns an armature of any other name into an extra root bone; if another object in the file is called Armature, it says so |
| Koikatsu | The game's own bone names and hierarchy, for making mods |
| No change | The readable bone names only |

Export Prep also removes what another program can't use: the outlines, the joint corrections' drivers (the correction bones stay as plain bones) and any low poly copies.

## Atlas: now or later

With an atlas, or No atlas, the materials become plain, matte Principled BSDFs that other programs read: one material per atlas, and a second, `… Atlas Blended`, for the materials that blend their transparency. They no longer have the character's shaders, so [Edit Material](edit-material.md) can't change their colours.

To change colours, or add meshes, before the atlas is made, choose **Later**. The Tools panel then shows **Make Atlas** at its bottom: click it when you're ready, with the same Atlas, Body mask and Largest atlas options.

After No atlas, Make Atlas can still make an atlas: it puts the character's own materials back first. Once an atlas is made, Make Atlas is greyed out; Ctrl+Z undoes it.

The body gets one atlas, the clothes of each outfit one, and the hair of each outfit one. With Separate clothing on, each piece stays its own object and the pieces of one outfit share an atlas.

The atlases that materials show are packed into the `.blend`. Every atlas picture is also saved in the export folder's `kkbp_blender_export/fbx_textures/`. The FBX has the textures it uses inside it, so it doesn't need that folder beside it: Unity and Unreal read them from the FBX. The dark atlas, and with Atlas of every texture the masks, are only there: no material uses them, so they aren't in the `.fbx`.

Once the atlas is made, showing another outfit in Blender no longer changes the body's mask.

## Merge Weights

Merge Weights gives the selected bones' weights to their parents and deletes the bones, for trimming a skeleton by hand. It isn't on the panel: select the bones, press F3 and search for Merge Weights.
