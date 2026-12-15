# Cut-out alpha is dithered on KK and KKS

KK's Template Set drew every `alpha` material blended, with transparency overlap on (Blender's default). Blended Eevee doesn't sort the faces inside one object, so on a closed shape such as a shoe the far side can land over the near side: a strap goes missing and the outline shows as a black patch. Turning overlap off makes it worse, because the depth prepass then ignores alpha and the object hides what shows through its cut-outs.

The game draws these materials differently. Most `alpha` clothes and accessories have textures whose alpha is only cut-outs: clear or solid, with no soft areas. Their shaders clip the alpha and write depth (xukmi's `MainAlphaPlus`: `_AlphaOptionCutoff` 1, `_AlphaOptionZWrite` 1). Eevee's dithered method does the same: it drops clear pixels and keeps depth, and it is grainy only where alpha is partial, which these textures barely have.

A Template Set row can now name a second render method, `cutouts`, used when the material's own main texture has only cut-outs. KK's `alpha` row is blended with `cutouts="DITHERED"`; KKS uses KK's set. The test is the texture's alpha histogram: at most 2% of its visible pixels (alpha over 2) are partial (alpha 3 to 252). The raw main texture decides, never the bakes: baking filters the edges, so every bake has soft edges.

On the Carmine card this makes the steampunk shoes, long gloves, inner top, lace panties and tongue dithered, matching the game; the lace bra (23% partial) stays blended. Face lines with soft edges (eyebrows, eyelines, nose line) stay blended. A line with only hard edges becomes dithered and looks the same.

## Considered Options

- **Dither every `alpha` material, as the SVS set does.** Grainy in the viewport on sheer fabric and soft face lines. Rejected.
- **Decide from the shader's `_AlphaOptionCutoff` and `_AlphaOptionZWrite`.** These exist only on some shaders (not the game's own `Shader Forge` ones), and would put shader names into the Template Set. The texture test works for any shader. Rejected.
- **Decide from the light bake's alpha.** The bake's edges are filtered, so it never looks like cut-outs. Rejected.

## Consequences

- An `alpha` material whose transparency comes only from a float, with a solid main texture, would be dithered. No such material is known in KK or KKS.
- Opening each `alpha` material's main texture with Pillow adds a fraction of a second per material to an import.
- The outlines copy their material's render method, so they follow.
