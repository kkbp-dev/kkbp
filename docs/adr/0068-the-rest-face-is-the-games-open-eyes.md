# The rest face is the game's open eyes

The game always shows an eye pattern, and never the eyes as open as the Basis has them: between blinks a KK or KKS character's eyes are 16% of the way to closed ("Eye Default", [ADR 0066](0066-eye-patterns-are-baked-at-the-look-corrected-openness.md)). Each eye key is a whole pattern moved from the Basis, so with every key at 0 the face in Blender had wider eyes than the game ever shows (issue #7), and a blink needed two keys: "Eye Closed" up and "Eye Default" down.

A Core Import Step, `rest_on_eye_default`, makes "Eye Default" the rest face of every mesh that has it. It runs on the meshes once the symmetry snap has made their Basis an exact mirror image ([ADR 0049](0049-the-importer-snaps-mirror-partners-and-lifts-the-upper-eyeline.md)), and before they are joined into Parts. The game's "Eye Default" is up to 17 µm off mirror-symmetric (a few µm on the face and eyelines), more than the snap pairs, so each vertex's offset is first averaged with its mirror partner's, mirrored; the new Basis stays an exact mirror image, for Blender's X Mirror. Then:

- the Basis takes "Eye Default"'s shape;
- each eye and gag pattern's key keeps where it puts the vertices, so one key at 1 is the game's face for that pattern, and "Eye Closed" from 0 to 1 is the game's blink;
- a pattern that moved nothing on a mesh, and so has no key there, gets one at the old Basis, where the game shows that mesh with it (the tears, which "Eye Default" moves and many patterns don't);
- every other key (mouth, eyebrows, tears) moves the vertices as far from the new Basis as before;
- "Eye Default" becomes "Eye Wide Open", which takes the eyes back to the old Basis, all the way open. It is a key the importer makes, like "Gag eyes", not an Expression Name.

A bundle exported with Freeze Shape Keys keeps its Basis, which already holds the maker's face ([ADR 0064](0064-freeze-shape-keys-keeps-the-makers-face.md)), and gets no "Eye Wide Open".

The Rigify Hook's face rig follows: KK's blink is "Eye Closed" alone, as SVS's already was, with the closed eyebrows ([ADR 0067](0067-eyebrow-patterns-have-closed-versions-for-the-blink.md)); a new Face Key Role, `eyes_wide`, is "Eye Wide Open", driven by the blink control and each eye's lid control moving up (each lid control by its half of the key); the Surprised preset opens the eyes wide. Without the key the lid controls only move down.

## Considered Options

- **Leave the Basis and drive "Eye Default" down as other eye keys go up**: the game's blend, but every eye key would need a driver, which clashes with the face rig's drivers and its sliders, and a user keying the shape keys by hand would still start from eyes the game never shows.
- **Leave everything and document it**: the user has to know to raise "Eye Default" and lower it while blinking.
- **Rebase on "Eye Default" (chosen)**: one key at a time matches the game with no drivers, and the fully open eyes stay reachable as a key of their own.

## Consequences

- With every key at 0, the face is the game's face between blinks. "Eye Default" is gone from Body; a scene or animation that keyed it now finds "Eye Wide Open", which does the opposite.
- The old KK blink, "Eye Closed" at 0.35 with "Eye Happy, Closed" at 0.7, was a soft close that never closed the eyes; KK's blink now closes them as the game does.
- The tears get keys for the eye patterns that didn't move them, at the old Basis, so they stay where the game shows them.
- On KK's and KKS's tears the gag patterns move them as "Eye Default" does, so their "Gag eyes" key drops out there and only Fiery Eyes' correction stays.
