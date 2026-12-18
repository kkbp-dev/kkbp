# A head mod's tongue takes the rigged tongue's weights by position

[ADR 0020](0020-one-tongue-with-mouth-keys-and-bones.md) merges the body's rigged tongue into the head tongue by vertex index, which needs the two to have the same vertices in the same order. The game's own heads do. A head mod brings its own tongue, while the rigged tongue stays the body's: of 238 KK face types exported with the Sample Card, 34 have a head tongue with other vertices (33 with one vertex more and every vertex in another order, one with 324 vertices against 246), and some are reshaped or scaled, from 1 cm to 5.9 cm long. The importer used to drop the rigged tongue for them and keep the head tongue as it was, weighted to the mouth cavity, so the tongue bones and the Rigify Hook's tongue controls moved nothing (issue 53).

Now, when the two don't match vertex for vertex, `merge_rigged_tongue` fits the rigged tongue's bounding box onto the head tongue's, moving and scaling each axis on its own. Each head tongue vertex then takes the weights of the nearest point on the fitted rigged tongue's surface, mixed from that face's corners, and the tongue bones move by the same fit. The tongue bends from the same places along its length as the game's tongue does. The Step logs, as information, how far the head tongue strays from the fitted rigged tongue. It doesn't warn: of the 34, the ones farthest off, at 0.3 to 0.43 of their size, are mostly 1 to 2 cm blobs, the game tongue shrunk out of sight by the head mod, which a user can do nothing about. The match by index still runs for every tongue that has the same vertices.

## Considered Options

- **Drop the rigged tongue, as before:** the head tongue keeps its mouth keys but doesn't follow the tongue bones. Rejected: the tongue rig is lost on about one face type in seven.
- **Keep both tongues, the head tongue for the mouth keys and the rigged one for the bones:** users would see one tongue and pose another, which ADR 0020 already turned down.
- **Nearest point without fitting the boxes first:** a scaled or shortened head tongue would take the weights of only part of the rigged tongue, so its tip wouldn't follow the tip bones.
- **Blender's Data Transfer modifier:** it needs the operator for applying a modifier and a temporary object, for what a BVH tree lookup does in a few lines.

## Consequences

- A head mod's tongue follows the tongue bones and the Rigify Hook's tongue controls. Characters don't need re-exporting.
- The tongue bones' rest positions follow the head tongue's size and place, so on a smaller tongue they sit closer together.
- The import no longer warns about these tongues; the log says how they were weighted.
- 20 of the 238 face types have no tongue of their own: 17 have no tongue mesh, and 3 model the tongue as a slot of the face mesh, with no Material Role. Their bundle's only tongue is the rigged one. It stays as the Character's tongue, weighted to the tongue bones, and the log says so. The game hides that tongue unless `tongueState` is 1, so the import shows a tongue the game's default look doesn't.
