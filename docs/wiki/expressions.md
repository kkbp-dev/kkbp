# Expressions

Every eye and mouth expression of the game comes into Blender as a shape key with an English name, and the rig has face controls and emotion presets for them.

![The Happy and Angry presets on a Koikatsu and a Summer Vacation Scramble character](images/expressions/presets.jpg)

## Shape keys

The body's shape keys are named by what they do, with their category first: `Eye Closed`, `Eye Happy`, `Mouth Big A`. They are the game's complete expressions, so one key at full gives the expression as the game shows it. The names are the same in all three games.

With every key at 0 the eyes are as open as the game shows them between blinks, and `Eye Closed` from 0 to 1 is the game's blink. `Eye Wide Open` opens the eyes all the way, wider than the game ever shows them. The eyebrows' `, Closed` keys are where a blink takes each eyebrow expression. A character exported with Freeze Shape Keys keeps the face it was exported with, and has no `Eye Wide Open`.

## The face rig

The [Rigify rig](rig.md) gives you a mixture of on-face controls and a 2D emotion board next to the head. They show with the Emotions and Eyes rows of Rig Layers.

![The face controls and the board beside the head, on a Summer Vacation Scramble character with outlines](images/expressions/face-rig.jpg)

On the face:

- **Blink**, between the eyes, closes both eyes and lowers the brows as it moves down, as the game's blink does, and opens the eyes wide as it moves up. The small control above each eye winks it, or opens that eye wide.
- **The brows**: the middle control raises and lowers both brows, and the one on each brow raises or lowers only that brow.
- **Emote**, the orange diamond on the forehead: up is sad, down is angry.
- **Each mouth corner** moves up (smile), down (frown) or out (wide).
- **The jaw**, under the chin, opens the mouth.

On the board:

- **Look** moves the eyes. The eyes also follow the yellow target in front of the face. Scale the target to make the irises bigger or smaller.
- **Mouth shape** picks the shape the jaw opens: A in the middle, I, O, E and U at the edges.
- **Open mood** is four more open shapes, which take over from the mouth shape when you push it. Only one open shape is ever on, so the teeth and tongue never move twice.
- **Mood** and **Mood 2** shape the lips and work with any open shape.
- **The sliders** are for the other eye, brow and open-mouth expressions, the gag eyes (how much, and which gag) and the tears.

### Presets

The Face panel in the sidebar's KKBP tab has twelve emotion presets, such as Happy, Laugh, Sad and Angry. A preset moves the controls, so you can adjust the face with them afterwards. Shift-click a preset to add it to the face as it is, and set how strong presets are with Strength. Reset Face puts every control back; Key Face keys them all at the current frame.

The panel's Eyes section sets whether the eye target follows the head and how much the lids close when the eyes look down. More Expressions has a slider for every expression no control reaches, and one for `Eye Closed`, which closes the eyes without moving the eyebrows and adds to the blink control.

Each game names its expressions differently, so the controls drive the keys that look right in each game: the same control may drive a differently named key in Koikatsu and in Summer Vacation Scramble.

## Gag eyes

The game's gag eyes (spirals, hearts, fiery eyes and so on) are one shape key, `Gag eyes`, and a dropdown:

1. Select the gag eyes object and open the Material tab, with its first material selected.
2. Under Surface, expand **Expression** and pick the expression in the `Gag expression` dropdown.
3. Raise the `Gag eyes` shape key on the body.

To change the gag expression during an animation, keyframe the `Number` value beside the dropdown.

![Three gag expressions and the dropdown](images/expressions/gag-eyes.jpg)

The gag eyes and the tears are hidden until an expression shows them, and the normal eyes hide while the gag eyes show.

## Face cards

Face cards (off by default) adds flat 2D eye and mouth cards in front of the face, with the character's eye textures. Potentially useful for a more 2D look, a side face, or for goofy expressions. They are in a collection that starts switched off: tick its checkbox in the Outliner to use them.

![The same face with face cards, with its normal eyes, and with the eyes hidden](images/expressions/face-cards.jpg)

From left to right: the face cards, the character's normal eyes, and the face with both hidden.

The cards sit in front of the character's blank face. Separate the eyes with [Separate eyes](#separate-eyes), hide the `Eyes` object, then set the `Eyeshadow` slider in the face material to a value of zero to hide the eyeshadow. Hiding both leaves the face without eyes, for drawing them another way.

## Separate eyes

Separate eyes (off by default) moves the eyes and eyebrows out of the body into their own objects, in an `Eyes and Eyebrows` collection. Their shape keys follow the body's. Use it to draw the eyes and eyebrows over the hair with the compositor. It also turns on the Cryptomatte Object and Material passes in the View Layer properties, which the compositor needs for that, and draws the eyebrows Dithered so the Cryptomatte picker can find them.

To do this on a character already imported, use Run Hook in the Tools panel and pick Separate Eyes.

## Per game

| | Koikatsu | Koikatsu Sunshine | Summer Vacation Scramble |
|---|---|---|---|
| Expression shape keys, face rig and presets | Yes | Yes | Yes |
| Tongue during mouth expressions | Moves with the mouth | Moves with the mouth | Stays still in most, as in the game |
