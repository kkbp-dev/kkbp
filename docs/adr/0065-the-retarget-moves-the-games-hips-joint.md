# The retarget moves the game's hips joint, not the torso control

Import Animation's retarget (D34) gives every mapped rig control its source bone's change of world rotation from rest, and moves the torso control as the source's hips move. It placed the torso at its own rest plus the source hips' movement, scaled by the torso control's rest height over the source hips' height. But the Rigify Hook's torso control isn't at the game's hips joint: on a KK character (kkbp-animations' female Reference Character) it sits about 6 cm below it (0.98 m against 1.04 m), and so does the rig's Hips bone. A turn of the body is a turn about the hips joint in the game, so turning it about the control instead moved the whole body: 6.1 cm on a Clip lying on a bench, 2.8 cm on one sitting at a table, 0.4–1.4 cm on standing ones. The scale was off by the same ratio (0.86 instead of 0.91 on that character), so a Clip that lowers the hips lowered them too little.

Measured on the mesh: the same character imported without the Rigify Hook, its game bones posed by each Clip's world rotations, against the Rigify rig after the retarget, every Body vertex's move from rest compared (matched by rest position; the two imports order vertices differently).

Now the torso is placed so the game's hips joint moves as the source's hips do, and the body turns about that joint. The ratio is the joint's height over the source hips' height. The whole-body shift is at most 0.4 cm on the six Clips measured.

The rig doesn't record where the joint is: the Rigify Hook moves every bone down when it stands the rig on the floor (ADR 0027). So `hips_joint` takes the bundle's rest position of the `hips` bone and adds the median offset between the bundle's rest positions and the rig's copies of the same bones. Most bones the Rigify Hook doesn't move otherwise; on that character the bones sampled are all off by the same 7.5 mm.

## Considered Options

- **Record the floor offset on the rig at import**: exact, but it changes the import for a value the retarget can work out from what the rig already has.
- **Line every control's rest direction up with the game's first**: the Rigify Hook bends the elbows and knees and moves the finger and ankle joints, so the rig's bones point differently from the game's at rest. Turning each control by that difference made the controls' joints land where the game's do, but the deform bones then turned the mesh by an extra fixed angle (the feet 17°). Without it each mesh piece already turns exactly as the game's bone does. Rejected.

## Consequences

- An animation imported before this lands its body a few centimetres from where the same import puts it now, more the more it turns or lowers the hips.
- The 5% arm stretch ("Lengthen arms") isn't a fix for this: measured on the mesh, it brings the hands about 1 cm closer to the game where the arms are bent and moves them 1.5–2.3 cm further off where they are straight or at rest.
