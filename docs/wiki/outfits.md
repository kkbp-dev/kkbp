# Outfits

A card's outfits all come into Blender in one import, each in its own collection.

![One character in two of its outfits](images/outfits/outfits.jpg)

## Changing outfits

Tick Export All Outfits when [exporting](exporting.md#options). In Blender's Outliner each outfit then has a collection (`Outfit 00`, `Outfit 01`, …), and only the first is visible. To change clothes, hide one collection and show another.

![The outfit collections in the Outliner](images/outfits/outliner.jpg)

Hair and accessories that belong to an outfit change with it. So does the skin each outfit hides: when exactly one outfit is shown, the KKBP plugin automatically loads the corresponding alpha mask into the body material, so the correct amount of skin shows at all times. Switching outfits can't be keyframed.

## Variations

With Export Variations ticked when exporting, the half-off states of the clothes (an unbuttoned shirt, a lifted top) are imported into an `Alts 00`, `Alts 01`… collection beside each outfit's collection, hidden. Show the one you want and hide the piece it replaces.

## Separate clothing

By default each outfit's clothes are one object. With Separate clothing on in the [Import Options](importing.md#import-options), each piece of clothing is its own object, named by its material, so a jacket can be hidden or shoes swapped.

## Low poly clothes and hair

Set Low poly clothes and hair in the [Import Options](importing.md#import-options) to Light, Medium or Strong to get a copy of each outfit's clothes and hair with fewer faces: half of them, a quarter or a tenth. The copies are in a hidden `Low poly 00`, `Low poly 01`… collection beside each outfit's. Animation plays back faster with them. Hide the outfit's collection and show its `Low poly` one; the body still gets that outfit's skin textures.

The copies have no outline, follow the rig like the originals, and share their materials, so a colour you change in [Edit Material](edit-material.md) changes both. To try another amount, pick it in the Import Options and run Low poly on the character with [Run Hook](hooks.md#running-a-hook-on-an-imported-character): the new copies replace the old. At Strong a layer of clothing can show through the one over it, such as a shirt through a jacket's sleeves, so try Light or Medium first.

## Body without clothes

Some mods reshape the body while clothes are on: Pushup, in Koikatsu and Koikatsu Sunshine, lifts and shapes the breasts while a bra or top is worn. The exporter then also captures the body as it is with every piece of clothing off, as the shape key `Body Without Clothes` on the body. Turn it up to 1 to see the body without the mod's shaping, for example with the outfit hidden. A character whose clothes don't change the body has no such key.

With the [Rigify rig](rig.md), a small BODY board beside the chest, in the NSFW row of Rig Layers, has the key's "Shape without clothes" slider. Only the body's shape changes: the breast bones and controls stay where they were. A character exported with an earlier KKBP needs exporting again to get the key.

The body still hides the skin under the shown outfit's clothes, because the outfit's alpha mask hides it. The board's "Show hidden skin" slider shows that skin: past its halfway point it turns the body material's Force visibility, and its outline's, from 2 to 0. Every character imported with the Rigify rig has this slider, with or without the key, unless SFW mode is on or the body uses the Principled shader, which shows all of the skin anyway.

## SFW mode

SFW mode (off by default) attempts to cover up some NSFW things: it deletes the NSFW parts of the body mesh and their bones, and the Body Without Clothes key. Turn it on before importing a character you will share or show on screen. With it on, the rig has no controls for the removed parts.

It is an attempt, not a guarantee: check the result before sharing.
