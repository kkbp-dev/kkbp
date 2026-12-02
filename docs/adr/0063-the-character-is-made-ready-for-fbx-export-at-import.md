# The Character is made ready for FBX export at import, in place

The importer has two uses: animating the Character in Blender, and using Blender to send it to another program. Export Prep refused a Character with a Rigify rig, which is the default, so a user could import, edit for an hour, and only then learn that the Character could not be exported. This issue was #3.

The import now makes the choice up front. The Import Option `use_rigify` becomes an **Armature** choice: **Rigify (for Blender)** (the default), **For FBX export**, and **FK armature**. For FBX export runs Export Prep as a Hook in the import, on the Character itself, and makes it an Export-ready Character. Its options (Target, Bones, Atlas, Body mask, Largest atlas) show in the import dialog when that choice is picked. Every edit the user makes then comes after Export Prep, so nothing is later made again over their work.

## Considered Options

- **Export Prep builds an export copy from a Rigify Character**, through the hidden metarig and the `DEF-` vertex groups: Rigify stays the only default and nothing is decided at import. But it has to undo the Rigify Hook's renames and added bones, and the copy is made again on every run, so edits made to the copy are lost.
- **Export the Rigify rig as it is**: about a thousand bones, constraints and drivers that FBX drops, the joint corrections among them, and `DEF-` chains that Unity's Humanoid mapping, VRM and Unreal's retargeting don't recognise.
- **Make FK the default**: the importer is for Blender first.
- **Choose at import, prep in place (chosen)**.

## Consequences

- There is no more `<name> export` copy Collection (ADR 0050's copy). The atlas materials are still plain Principled BSDFs, now on the Character itself.
- The Character records what was done (`kkbp_export_target`, `kkbp_atlased`). An FK Character that Export Prep has run on is an Export-ready Character too. The Tools button follows the state: Export Prep on an FK Character, Make Atlas on an Export-ready Character whose Atlas was Later, greyed out once atlased or on a Rigify Character, where it says to import For FBX export.
- **Later** keeps the KK shaders, so Edit Material still works, until Make Atlas. **No atlas** gives each material its own plain Principled material with its own light texture, so every choice gives an FBX with textures. After either, the KK materials are gone and the atlas can't be made again; Ctrl+Z undoes it.
- An atlas is made per Outfit and Part type: the body alone, each Outfit's clothes, each Outfit's hair. Without Separate meshes these are the objects the atlas was already made per. With it, an Outfit's pieces stay separate objects and share one atlas.
- The body's alpha mask changes with the Outfit shown (ADR 0055), but an atlas has one. Body mask chooses: the shown Outfit's (the default, the first Outfit at import), none, or every Outfit's, which also writes one full body light atlas per Outfit as a PNG for the user to swap in.
- One FBX holds every Outfit. Showing another Outfit in Blender after the atlas no longer changes the body.
- The joint corrections' helper bones, constraints and drivers are removed; the correction bones stay as plain bones. Outlines are left out. The Shader and Low poly options are hidden for this choice; SFW and Separate meshes stay.
- The atlas images the materials show are packed into the `.blend`, so the Cache stays safe to delete (ADR 0030). The FBX, the per-Outfit PNGs and the dark atlas go in `kkbp_blender_export/` inside the Export Bundle, which is not safe to delete.
- Exporting animation is left out. The Rigify rig is never exported.
- Saved defaults move over: `use_rigify` on becomes Rigify (for Blender), off becomes FK armature.
