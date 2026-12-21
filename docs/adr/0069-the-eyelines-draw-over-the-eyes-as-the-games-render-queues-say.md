# The eyelines draw over the eyes, as the games' render queues say

In KK and KKS, Body's eye whites, eyes and eyelines are all Blended (`library/sets.py`), and Eevee draws one object's Blended materials in slot order, with nothing in front hiding what is drawn after it. The bundle lists the eyelines before the eye whites and the eyes, and `order_material_slots` kept that order. So the eye whites and the eyes were drawn over the eyelines wherever the face didn't hide them. With the eyes closed, the eye white showed as a white sliver past the upper eyeline at each eye's outer corner, and as a white and blue strip along the lid. With the eyes open, the eye white drew a thin line over the upper eyeline. On the KK Sample Card, ray casts through the sliver hit the upper eyeline first, fully opaque, then the eye white, with the face behind both: the eyeline covers the spot, but it was drawn first.

The game draws them the other way round. Its eye shaders (`toon_eyew_lod0` for the eye whites and eyelines, `toon_eye_lod0` for the eyes) blend over what is already there, don't write depth, and skip pixels below alpha 0.5. The draw order comes from the head prefab (`abdata/chara/bo_head_00.unity3d`). There, each eye renderer has a `SetRenderQueue_Custom` that sets its material's render queue. Each has two values: one for the "eyes in front of hair" setting (`ChaFileFace.foregroundEyes`, or the game's config) and one for without it:

| | KK | KKS |
|---|---|---|
| eyebrow | 2800 / 2900 | 2805 / 2905 |
| eye whites | 2801 / 2901 | 2801 / 2901 |
| eyes, gag eyes | 2802 / 2902 | 2802 / 2902 |
| upper and lower eyeline | 2803 / 2903 | 2803 / 2903 |
| eyeline shadow | 2902 (its material's own) | 2804 / 2904 |

So in both Games, with either setting, the eye whites draw first, then the eyes, then the eyelines.

SVS has no eyelines; its upper eyelash (Material Role `eyelash`) takes their place. Its materials carry their render queues themselves, read from `Material.renderQueue` in the maker on the SVS Sample Card: eyebrow 2800, eyes and eye whites 2801 (one material), eyelid 2802, eyelash and gag eyes 2803. So SVS too draws the eyes before the eyelash. Its eyes and eyelash are Blended in Blender (`library/sets.py`), and the bundle listed the right eye after the eyelash, so with the lid closed the right pupil drew over the eyelash (issue 67).

`order_material_slots` now moves the eyes and eye whites (Material Roles `eye_white`, `eye_l`, `eye_r`) to just before the first eyeline (`eyeline_lower`, `eyeline_upper`, `eyeline_shadow`, and SVS's `eyelash`), if one of them comes after it. `draw_eye_whites_before_eyes` then puts the eye whites before the eyes, as before. The eyeline shadow stays just after the upper eyeline, where KKS and KK with the eyes in front of the hair draw it. SVS's eye whites move with its eyes; they are Dithered, which Eevee draws before any Blended material whatever its slot. The Separate Eyes Hook keeps the order in the `eyes` Part.

## Considered Options

- **Export each material's render queue and sort the slots by it**: exact for head mods and modded shaders that bring queues of their own, but a contract change, and Characters would need re-exporting. The queues come from the head prefab, the same for every card, and the KKUTS card this was found on looks the same in the game.
- **Move the eyelines forward with a delta location, as the gag eyes and tears (ADR 0061)**: they are on Body, in one object with the eyes, and Eevee sorts only between objects.
- **Draw the eye whites Dithered, as SVS**: Eevee draws Dithered materials before Blended ones, so the eyelines would cover them, but the eyes would still draw over the eyelines, and dithering leaves noise in the eye whites' edges.

## Consequences

- The eyeline shadow draws over the upper eyeline in KK as well. With the eyes in front of the hair off, the game draws it under the upper eyeline.
- The eyebrow keeps its place before the eyes. KKS draws it last, but it doesn't overlap them.
- The game drops the eyelines' pixels below alpha 0.5, and Blender blends them, so the eyelines' soft edges still differ a little from the game's.
