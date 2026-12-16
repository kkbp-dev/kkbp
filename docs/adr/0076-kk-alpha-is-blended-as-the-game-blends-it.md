# KK alpha is blended as the game blends it

A see-through KK material showed much more of what's behind it in Blender than in the game. Measured on one Card in the KK maker, with the same camera and the pantyhose on and then off, the skin showed through at 16–20% of its brightness under the `xukmi/MainAlphaPlus` pantyhose, and at 15–30% under the stock `Shader Forge/main_alpha` ones. The imports showed 40% and 62%. The light bakes' alpha on the legs is 0.81 and 0.65.

Blended on gamma-encoded colours, alpha a lets 1 − a of the colour behind through: 19% and 35%, which is what the game shows. Blender blends in linear light, where 1 − a of the light gets through, and that shows on screen as about (1 − a)^(1/2.2) of the brightness. The player settings of both games say Linear colour space, but the light and dark bakes come out sRGB-encoded (library-from-code.md, "Colour spaces and the grade"): the shaders write encoded colours, so the maker blends them as encoded values. The same holds for KKS, whose bakes come out the same way.

`.KK alphamask parser`, which every KK shader group and variant reads the light alpha through, turns it into 1 − (1 − a)^2.2 (`KK_BLEND_GAMMA` in `kkbp/library/__init__.py`), so the linear blend lets through what the game's blend does. That is exact for a black layer over anything, and close for other colours. Alpha under 0.05 still draws nothing. This replaces a smoothstep from 0.05 to 1, which made partial alpha only a little more opaque.

SVS blends in linear light as Blender does, with its own `.SVS alphamask parser`. When `swap` puts KK's variants on an SVS material (ADR 0057), it adds nodes in the same frame, `kkbp.masks.light.*`, that feed the variant 1 − (1 − a)^(1/2.2), which the parser turns back into a. They are rebuilt on every swap, and the light alpha is linked straight again before they go.

## Considered Options

- **Keep the smoothstep:** at a = 0.81 it gives 0.89, which still shows 36% through. Rejected.
- **Change the light bakes' alpha in the exporter:** the bundle's alpha would no longer be the game's, and every Character would need re-exporting. Rejected for a change in the shader.
- **A Game switch on the parser:** every KK shader group and variant would need a new input for the one Game whose own templates don't use the parser. Rejected for the swap nodes SVS already gets.

## Consequences

- Every KK and KKS material with partial alpha draws more opaque than before, as in the game: tights and sheer cloth, and the soft edges of eyebrows and eyelines. Characters don't need re-exporting.
- The template version is 5, so a file that holds the older groups appends the new ones beside them.
- A converted SVS material looks as before.
