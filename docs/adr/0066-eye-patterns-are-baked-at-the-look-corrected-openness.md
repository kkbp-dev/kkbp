# Eye patterns are baked at the look-corrected openness

Expressions bakes each pattern at its controller's open rate, and for the eyes that was `OpenMax`, which `ChangeEyesOpenMax` caps at 0.92. The game never shows the eyes that open. Every frame its face controller, `FaceBlendShape`, replaces the eyes' maximum with a corrected one, `FBSBase.SetCorrectOpenMax`, and the eyes' blend shapes use that:

- the maximum is at most 1 − `EyeLookUpCorrect`;
- looking down lowers it by up to `EyeLookDownCorrect`, looking to the side by up to `EyeLookSideCorrect`, each scaled by the square root of the look rate (`MathfEx.LerpAccel`);
- the horizontal look rate is the first eye's angle mapped onto its bending range (`EyeTypeState.minBendingAngle`..`maxBendingAngle`), so on a lopsided range an eye looking straight ahead still has a rate.

KK and KKS characters have `EyeLookUpCorrect` 0, `EyeLookDownCorrect` 0.33 and `EyeLookSideCorrect` 0.17, and a bending range that gives the first eye a rate of 0.221 straight ahead, so the eyes open to 0.92 − 0.92 × 0.17 × √0.221 ≈ 0.846 looking straight ahead. The baked keys were 8% of the way to their closed shapes where the game shows 16% (issue #7). SVS characters have no side correction, so straight ahead their eyes open to 0.92, as baked.

Each adapter now works out the straight-ahead openness from the character's own `FaceBlendShape` and look controller with the game's formula (`AdapterKit/LookCorrection.cs`), bakes every eye pattern at it, and logs it. The eyebrows and mouths are unchanged: the face controller corrects only the eyes.

## Considered Options

- **Keep `OpenMax` (before)**: every eye key closes less than the game shows it.
- **The live corrected value at capture**: what the game shows during the export, but the export's look target sits a little above the eyes and the head moves with the pose, so it changed from one export to the next (0.820 in KK and 0.829 in KKS for the same target).
- **The game's formula for a straight-ahead look (chosen)**: the same every export, and what the game shows while the character looks straight ahead.
- **Read the correction values once and write them into the adapters**: they are on the character's prefab and could differ between head types or with mods.

## Consequences

- Characters exported before this need re-exporting for the eye keys to match the game.
- The look correction also follows where the eyes look, so a character looking down or to the side in the game has lower lids than any key. The Rigify Hook's eyelid follow adds that on top.
- In Blender, "Eye Default" is now the open face the game shows, about 16% of the way to "Eye Closed" in KK and KKS. The importer makes it the rest face, and the eyes opened all the way "Eye Wide Open" ([ADR 0068](0068-the-rest-face-is-the-games-open-eyes.md)).
- The auto-export request's `"face"` member sets the maker's face after the card loads, so a Freeze Shape Keys export can capture what the game shows, such as a closed blink, to check this against.
