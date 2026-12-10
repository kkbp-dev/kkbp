# Freeze Shape Keys keeps the maker's face

Before capturing, the adapters set the face to pattern 0 on the eyes, eyebrows and mouth, each opened all the way, and Expressions bakes every pattern at the controllers' open rates. Freeze Shape Keys bakes the blend-shape weights the game shows into the meshes, so it froze that reset face instead of the maker's: every Character came out with its mouth wide open, whatever its expression (issue #30).

With Freeze Shape Keys, the adapters now leave the patterns and open rates as the maker has them. The meshes are captured, which freezes them, and only then is the face reset, before Expressions bakes the patterns. Without the option nothing changes.

## Considered Options

- **Freeze the reset face (before)**: the option did nothing a user could choose.
- **Keep the maker's face throughout**: Expressions would bake every pattern at the maker's open rates, so a Character saved with a closed mouth would get its `Mouth …` keys closed too.
- **Keep it for the meshes, reset it for Expressions (chosen)**: the expression keys are the same as in an export without the option. In Blender they still add to the frozen face.

## Consequences

- Blinking is still turned off, but only when it is on: turning it off opens the eyes all the way, which is the maker's face between blinks, and turning it off again when it is already off would undo the open rate the maker set. The eye-look target is still reset, and KK lowers the eyelids a little as the eyes look ahead (the face controller's look correction), as the maker does. Expressions bakes the eye patterns at that straight-ahead openness too ([ADR 0066](0066-eye-patterns-are-baked-at-the-look-corrected-openness.md)).
- On SVS the option had frozen nothing at all: IL2CPP copies the game's vertex array when it is passed as a `Vector3[]`, so the frozen shape went into a copy that was thrown away. The SVS capture now copies the vertices and normals into managed arrays once and works on those.
- A gag-eye pattern hides the eyes, and the capture leaves hidden objects out, so a frozen export would have no eyes. With Freeze Shape Keys and a gag-eye pattern the export stops with a message asking for another eye pattern.
