# The Outlines Hook leaves out what the games draw without an outline

The Outlines Hook outlines Body with one Solidify modifier: flipped normals, 0.5 mm thick, centred on the surface. It covered every Body face, so the eyes, eye whites, eyelines, eyebrows and nose line each got a black shell (the body's outline material, through the material offset) half a millimetre behind them. On KK's thin lower eyeline the shell and the eyeline drew through each other as black diagonal stripes, with the eyes open or closed. Past the outer corner of a closed eye the eyelines' shells showed as short black strokes.

The games draw none of these with an outline. Their shaders' passes, read from the game's asset bundles:

| Game | An outline pass | No outline pass |
|---|---|---|
| KK | `main_skin` (face, body), `main_item` (teeth, tongue): an `OUTLINE` pass | `toon_eyew_lod0` (eye whites, eyelines, eyebrows), `toon_eye_lod0` (eyes), `toon_nose_lod0` (nose line) |
| KKS | `Koikano/main_skin`, `main_clothes_item`: a pass that culls front faces | `Koikano/main_eyew`, `main_eye`, `main_nose` |
| SVS | `LIF/lif_main_skin_head`: an `ExtraPrePass` that culls front faces | `lif_main_eye`, `lif_main_eyebrow`; `lif_main_eyelid`'s `ExtraPrePass` culls back faces, so it is no outline |

So the Hook gives the modifier no thickness on the vertices of Body's faces whose material has a Material Role in `NO_OUTLINE_ROLES`: the eye whites, both eyes, the three eyelines, the eyebrows, the nose line, and SVS's eyelashes and eyelids (the eyelash shader comes from a mod bundle and wasn't read). It uses the `Outline thickness` vertex group that the face mask already thins in SVS ([ADR 0033](0033-svs-gag-keys-close-the-eye-seam.md)), keeping the mask's weights elsewhere. A vertex that a face with another material also uses keeps its weight, so the face and body around the eyes keep their outline. The Material Roles are the same in every Game, so the Hook needs no Game check.

## Considered Options

- **An invisible outline material for those faces**: the material offset maps each slot to one outline slot, so every eye material would need a transparent outline slot of its own, and the eye parts would still move out with the face.
- **A modifier per Part**: Body is one object, so the eyes would have to be split off first, which only the Separate Eyes Hook does.
- **No thickness through the vertex group (chosen)**: one vertex group, already there for SVS.

## Consequences

- The stripes on KK's lower eyeline and most of the black strokes at the closed eye's corners are gone. A few strokes from the face's own outline remain at the corners.
- The eye parts no longer move out with the face by a quarter of a millimetre, so they stay where the game draws them; their edges move by about that much in a close-up. No eyeline goes behind the face on the KK Sample Card, open or closed.
- Every Body with outlines now has the `Outline thickness` group, KK's and KKS's too. Export Prep takes it off with the outlines, since it has no bone; it used to leave SVS's on.
- The gag eyes and tears are Parts of their own and never had an outline; the teeth and tongue keep theirs, as in the game.
- Body now matches what the Separate Eyes Hook already did for the eyes and eyebrows it splits off: it turns their copy of the modifier off.
