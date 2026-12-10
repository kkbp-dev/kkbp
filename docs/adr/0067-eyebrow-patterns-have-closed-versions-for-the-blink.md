# Eyebrow patterns have closed versions for the blink

The game's eyebrows blink with the eyes: the eyebrow controller, `FBSCtrlEyebrow`, has `SyncBlink` on and takes the eyes' open rate, so at the bottom of a blink each eyebrow pattern is at its closed shape. The expression tables named no closed versions for the eyebrows, so a closed face in Blender, "Eye Closed", left the eyebrows where they are with the eyes open. Measured with the auto-export `"face"` member and Freeze Shape Keys (issue #7), the eyebrows drop at the bottom of a blink by 3.8 mm in KK and 4.1 mm in KKS, and by up to 2.3 mm in SVS, where they also squash.

Every eyebrow pattern in the KK and KKS tables now has a `closed_name`, `Eyebrow <pattern>, Closed`, which the exporter already bakes at open rate 0 and drops where it equals the open one (Schema Version 1.4 adds the names). Each KK pattern has its own closed shape, up to 4.4 mm from the Default pattern's drop added to it. SVS already had the Default pattern's closed shape as a game pattern of its own, pattern 4, named "Eyebrow Default, Closed", which matches the game's blink exactly; its other patterns get closed names too, but on the Sample Card they close to their open shapes and aren't written.

The Rigify Hook's blink, the `blink` Face Key Role, now adds "Eyebrow Default, Closed" in every Game. The eyelid follow, which closes the lids as the eyes look down, leaves the eyebrows out: the game's look correction changes only the eyes' maximum, not the eyebrows'.

## Considered Options

- **No closed eyebrows (before)**: a blink in Blender keeps the eyebrows up, and nothing can bring them down to where the game puts them.
- **Only "Eyebrow Default, Closed" in KK and KKS**: enough for the blink, but the game closes each pattern to its own shape, which differs from the Default drop by several millimetres.
- **A closed version for every eyebrow pattern (chosen)**: what the game shows for any pattern at the bottom of a blink; the closed versions identical to their open ones are dropped, as for the mouths.
- **The eyebrows in a Face Key Role of their own on the lids control**: a preset reaches a role through a control that drives that role alone, so the blink presets would lose the lids control.

## Consequences

- Characters exported before this have no closed eyebrows in KK and KKS; their blink in the Rigify Hook stays as it was, since a role keeps only the keys Body has.
- KK and KKS bodies gain up to 17 eyebrow keys.
- The blink always lowers the eyebrows by the Default pattern's closed shape, whichever eyebrow key is on: the face rig has one blink, not one per eyebrow pattern.
