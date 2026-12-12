# NSFW meshes are an NSFW Part in a hidden Collection

KK and KKS keep a male Character's NSFW meshes apart from the body: `o_dankon` and `o_dan_f`, under the body's `n_dankon`, which is the game's `S_Son` reference object. The KK and KKS adapter had them on its never-exported list as stand-ins, so a male Character came out with its `cm_J_dan` bones and none of the meshes they move.

The game shows `S_Son` only while the bottom and the underwear aren't both on, unless the status flag `visibleSon` says to show it anyway, and never when the Card's `visibleSonAlways` is off. That flag is on for males and off for females, unless a mod turns it on. So a male Character in its starting Outfit usually has `S_Son` hidden while the Body Pass captures. The adapter:

- Sets `visibleSon` before the Body Pass settles, so the game itself shows `S_Son` whenever the Card allows it, and puts the flag back after the Body Pass (and in `Restore` if the export fails). A Card whose `visibleSonAlways` is off still has none.
- Captures the meshes under `S_Son` with the other Body Pass meshes: baked, read for the Body Without Clothes key (ADR 0072), and marked `nsfw` in `body.json` (Schema Version 1.6). The mark comes from the game's own reference object, not from the meshes' names.

The mosaics (`o_mnpa`, `o_mnpb`) and the condom (`o_gomu`) stay on the never-exported list. SVS's adapter keeps leaving its male parts out: there is no male SVS card to check a capture with.

The importer makes the `nsfw` meshes one Part with Part Role `nsfw`, `NSFW <name>`, and puts it alone in an `NSFW <name>` Collection inside the Character's, hidden in the viewport and in renders, coloured violet. It is skinned to the armature like Body. Convert shaders converts its materials and Outlines outlines it like the hair and clothes; Export Prep readies it like any other Part. SFW deletes it and its Collection, before it deletes the vertices and bones of Bone Group `nsfw`.

## Considered Options

- **Find the meshes by their bones' weights** (every vertex on an `nsfw` bone), with no contract change: a mod's NSFW meshes can be weighted any way, and the body itself has vertices on `nsfw` bones. Rejected for a flag the exporter sets from the game's own object.
- **A Material Role for the NSFW meshes' materials**: a material says how something is drawn, not which mesh it is on, and a mod's NSFW meshes can come with any material. Rejected for a flag on the mesh.
- **Show `S_Son` by setting it active**: the game sets its visibility again every frame (`ChaControl.UpdateVisible` in `LateUpdate`), and it would show it even on a Card whose `visibleSonAlways` is off. Rejected for the game's own flag.
- **Capture the meshes during the Body Without Clothes read**, when the game shows `S_Son` with the clothes off: that read only reshapes meshes already captured; capturing there would need its own bakes and expressions. Rejected.
- **Join them into Body**: they could then only be hidden by editing the mesh. Rejected for a Part the user shows by turning its Collection on.

## Consequences

- Characters need re-exporting to get their NSFW meshes. A bundle before 1.6 has no `nsfw` meshes; an importer before 1.6 joins the `nsfw` meshes into Body, shown.
- The NSFW Collection starts hidden; turning it on shows the NSFW Part.
- The Rigify rig's NSFW bone collection, which holds the NSFW bones and the body board, is apart from the NSFW Collection: each is shown on its own.
