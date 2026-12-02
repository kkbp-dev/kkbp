# Export Prep

Export Prep readies a character for another program, such as Unity, VRM, VRChat or Unreal: it renames and simplifies the skeleton for the target and packs the textures into an atlas. It works on the character itself, so any changes you make after it, such as editing the mesh or painting weights, go into the export.

![A character beside its light atlas](images/export-prep/atlas.jpg)

## Importing for export

In the Import Options, set **Armature** to **For FBX export**. Export Prep's options show below it. Set them and import: the character arrives ready to export.

The Rigify rig can't be exported. If you imported with Rigify (the default), import the character again For FBX export. A character imported with the FK armature can still be readied afterwards: select it and click Export Prep in the Tools panel.

Export Prep needs the character's export folder to still be where it was imported from.

## Exporting

Export Prep sets up an FBX exporter on the character's collection (Collection properties > Exporters), which writes to the export folder's `kkbp_blender_export/` and embeds the textures in the `.fbx`. Click Export there, or change its path first. For VRM, use a VRM add-on.

The FBX holds every outfit, the hidden ones too, on one skeleton: show and hide them in the other program.

![The Export Prep options](images/export-prep/dialog.jpg)

## Options

| Option | Choices |
|---|---|
| Target | VRM, VRChat, Unreal, Koikatsu, No change. Adjusts the skeleton and bone names to suit the target |
| Bones | **Very simple** merges the deform details, the face and the tongue into their parents. **Simple** merges the helper bones only. **No change** keeps every bone |
| Atlas | **Atlas** makes one atlas each for the light, dark and normal textures. **Atlas without the eyes** leaves the eyes their own textures. **Atlas of every texture** includes the detail, alpha and colour masks. **No atlas** gives each material a plain material with its own textures. **Later** keeps the character's shaders for now (see below) |
| Body mask | **Shown outfit** hides the skin under the shown outfit's clothes in the body's atlas. **None** shows the skin everywhere. **Every outfit** also saves a body atlas for each outfit in `kkbp_blender_export/`, named `… main.light (Outfit 01).png`, to swap onto the body's material when that outfit is worn |
| Largest atlas | 2048, 4096, 8192 (default) or 16384 px. An atlas that would be larger is split into several; nothing is scaled down |

Export Prep also removes what another program can't use: the outlines, the joint corrections' drivers (the correction bones stay as plain bones) and any low poly copies.

## Atlas: now or later

With an atlas, or No atlas, the materials become plain, matte Principled BSDFs that other programs read: one material per atlas, and a second, `… Atlas Blended`, for the materials that blend their transparency. They no longer have the character's shaders, so [Edit Material](edit-material.md) can't change their colours.

To change colours, or add meshes, before the atlas is made, choose **Later**. The Tools panel then shows **Make Atlas** in place of Export Prep: click it when you're ready, with the same Atlas, Body mask and Largest atlas options. It runs once; Ctrl+Z undoes it.

The body gets one atlas, the clothes of each outfit one, and the hair of each outfit one. With Separate meshes set to Separate all clothing, each piece stays its own object and the pieces of one outfit share an atlas.

The atlases that materials show are packed into the `.blend`. Every atlas picture is also saved in the export folder's `kkbp_blender_export/`. The dark atlas, and with Atlas of every texture the masks, are only there: no material uses them, so they aren't in the `.fbx`.

Once the atlas is made, showing another outfit in Blender no longer changes the body's mask.

## Merge Weights

Merge Weights gives the selected bones' weights to their parents and deletes the bones, for trimming a skeleton by hand. It isn't on the panel: select the bones, press F3 and search for Merge Weights.
