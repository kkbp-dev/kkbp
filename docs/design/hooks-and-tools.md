# Built-in Hooks and tools

The Hooks that run after the Core Import, and the tools used on an imported Character. Terms are in [CONTEXT.md](../../CONTEXT.md); how Hooks are registered, ordered and switched is in [import-pipeline.md](import-pipeline.md). The decisions cited as D14 to D47 are in [README.md](README.md#hooks-and-tools).

## Hooks

The built-in Hooks are modules in `importer/kkbp/builtin/`. They run in the order of `BUILTIN_HOOKS` (`pipeline/steps.py`), each when its switch option says so.

| Order | Hook (name in `BUILTIN_HOOKS`) | Options | Default | Asset file |
|---|---|---|---|---|
| 1 | Convert shaders | `convert_shaders` (choice): `off` "Eevee", `eevee_mod`, `cycles`, `cycles_classic`, `principled` | `off` | none: the variants are in `library.blend` |
| 2 | Separate Clothing | `separate_clothing` (bool) "Separate clothing"; the panel shows it after Outlines (`PANEL_AFTER` in `ui/options.py`), since it must run before them | off | none |
| 3 | Outlines | `use_outlines` (bool) | on | `outlines.blend` |
| 4 | Face cards | `use_face_cards` (bool) | off | `face_cards.blend` |
| 5 | SFW | `sfw_mode` (bool) | off | none |
| 6 | Rigify | `armature` "Import for" (choice, shared with Export Prep): on for `rigify` "Blender (Rigify)"; `fbx_export` "FBX export" and `fk` "Blender (FK armature)" are off | `rigify` | `rigify.blend` |
| 7 | Separate Eyes | `separate_eyes` (bool) | off | none |
| 8 | Export Prep | `armature`: on for `fbx_export`. `export_target`, `export_bones`, `export_atlas` (with `later`), `export_body_mask`, `export_atlas_size` | off | none |
| 9 | Low poly | `low_poly` (choice): `off` "Off", `light` "Light (50%)", `medium` "Medium (25%)", `strong` "Strong (10%)" | `off` | none |
| 10 | Sun | `use_sun` (bool) | off | none |
| 11 | Delete default scene | `delete_default_scene` (bool) | on | none |

The Core Import welds the copies of each vertex before any Hook runs ([ADR 0047](../adr/0047-the-exporter-makes-vertex-copies-one-and-mirrors-the-body.md)). SFW comes before Rigify so the rig is built without the bones it deletes. Separate Eyes comes after Rigify so the new Parts are made on the finished rig. Export Prep runs instead of Rigify, after every Hook that changes the meshes it atlases; For an FBX export, Convert shaders, Outlines, Face cards, Separate Eyes, Low poly and Sun don't run (`export_ready.NOT_FOR_FBX_EXPORT`, [ADR 0063](../adr/0063-the-character-is-made-ready-for-fbx-export-at-import.md)), and the panel hides their options. The panel lists the Import for choice first, with Export Prep's options below it as "FBX options". Low poly copies the finished clothes and hair, so it comes after every Hook that changes them. Sun comes after the Hooks that add Parts; its light reaches the whole Character Collection, so Parts added later are lit too. Delete default scene runs last, once every object the other Hooks add is in the file.

### Convert shaders (`shaders.py`)

Swaps the materials of the body, hair, clothes, alternate clothes and NSFW Part to another shader variant with `templates.swap` (D18). The tears and gag eyes keep their own templates.

- `eevee_mod`: the eyebrows, eyes, upper eyeline and eye whites keep the Eevee shader and are always lit; the face and body normals are reset so no seam shows at the neck. The face shades through `.SDF_Cel_Shader`, whose SDF and hair contact shadows mask are drawn in KK's face UV layout; a face whose template is in `library.FACE_SDF` (SVS's) gets a copy of the group, `.SDF_Cel_Shader SVS`, holding its Game's images, made once per file.
- `cycles` and `cycles_classic`: the eyelines and eyebrows draw without shadows, and the eyelines move forward a little so they don't sink into the face.
- `principled`: a `.Principled` variant group, a very simple material.

### Separate Clothing (`separate.py`)

When on, splits each `outfit` Part into one Part per material, named by material Id (D17).

### Outlines (`outlines.py`)

Gives the body, hair, clothes and NSFW Part a Solidify modifier and a black outline material for each of their materials (D19). The face outline mask is chosen by the face material's template, and Body's modifier has no thickness where the mask hides the outline (D57), nor on the eyes, eyelines, eyebrows and nose line, which the games draw without an outline (ADR 0070). The outline materials get a black viewport colour. The Hook skips itself for the Cycles and Principled shader variants, which draw outlines badly.

### Face cards (`face_cards.py`)

Adds 2D eye and mouth cards in front of the face, in a Collection that starts hidden, with Part Role `face_card` (D20). Each image node tries its Material Roles in order, and a node none of them fills is unlinked (D63).

### SFW (`sfw.py`)

Deletes the vertices and bones of Bone Group `nsfw` and, by exact name, the nipple and breast bones listed under "Bones found by name" (D21). It also removes the Body Without Clothes key, found by its expression category `body` ([ADR 0072](../adr/0072-the-body-without-clothes-key-undoes-what-clothes-do-to-the-body.md)), and deletes the NSFW Part and its Collection first ([ADR 0074](../adr/0074-nsfw-meshes-are-an-nsfw-part-in-a-hidden-collection.md)).

### Rigify (`rigify/`)

Turns the armature into a hidden metarig (still `ch.armature`), generates a Rigify rig with Part Role `rig`, and moves the meshes onto it (D22). Blender's Rigify add-on is turned on and kept on by Setup, after Pillow ([ADR 0073](../adr/0073-setup-keeps-rigify-on.md)); if it is off at import, the Hook turns it on for the session only, never saving Preferences, and warns. The code is a `RigBuild` handed to the phases of `metarig/` and `finish/`, with every name in `names.py` ([ADR 0043](../adr/0043-rigify-rewritten-and-checked-by-a-rig-fingerprint.md)).

- **Names.** The Role bones are renamed to readable names (`Left arm`, `Hips`) from a Bone Role table before generating (D23). Accessory bones called `root`, `torso` or `head`, and duplicate names, are renamed so they don't clash with Rigify's own. Every generated bone keeps its bundle Id in its `id` property.
- **Optional parts** are made when the skeleton has their bones: the skirt, the tongue, Better Penetration, the head and the male parts.
- **Bones.** The Hook re-aims the bones its rig needs ([ADR 0017](../adr/0017-bone-tails-from-the-game-rotation.md)), then connects and parents them. It adds chest and butt bones, the head tracking bones (`metarig/head_track.py`) and handle bones.
- **Eyes.** The eye controller (a metarig-only bone the head track target is placed from), the eye UV warps and the Left and Right Eye vertex groups come from Bone and Material Roles (D25).
- **Hands.** The wrists are aimed and the palms made on every skeleton; SVS's fingertips and thumbs are aimed from their vertex groups ([ADR 0045](../adr/0045-every-skeleton-gets-aimed-hands-and-palms.md)). Finger rolls, the edits to the joint-correction bones and the nipple widgets run only when the skeleton has every joint-correction bone they name (D24, [ADR 0022](../adr/0022-kk-rigify-extras-gated-on-their-bones.md)).
- **Joint corrections.** The Core Import's joint corrections are put back on the generated rig ([ADR 0038](../adr/0038-joint-corrections-copy-the-games-rules.md)).
- **Tongue.** The single tongue is rigged on Body ([ADR 0020](../adr/0020-one-tongue-with-mouth-keys-and-bones.md), [ADR 0039](../adr/0039-the-tongue-is-part-of-body.md)).
- **Skirt.** Found by the game's indexed names, `cf_d_sk_top` and `cf_d_sk_00_00` to `cf_j_sk_07_05` (`names.skirt_bone`): all 48, or there is no skirt rig.
- **Teeth bones** (`metarig/teeth.py`; every rig gets them). The faces with the `teeth` Material Role are split into an upper and a lower row by connected piece. Each row gets the controls `Teeth <row> L2`, `L1`, `C`, `R1`, `R2` (ends, halfway, middle) in the `Face (MCH)` collection. Under each mouth bone the teeth are weighted to, a control has a hidden bone that copies it and takes those weights, so the teeth follow the mouth bones exactly as they would without the controls.
- **Widgets.** Each Character gets its own widgets; the fixed widget meshes come from `rigify.blend`. The Bone Widgets collection becomes the Junk collection. Junk holds a `Widgets` collection, excluded from the view layer and disabled in viewports and renders, with the widgets, Rigify's widget collection and the metarig. The view layer's exclusion stays in the file it was set in; the collection's own switches go with the Character's asset into another file, so its widgets don't show there. The face board's labels are one of those widgets: one mesh of text, the custom shape of the `Face board labels` bone in the Emotions bone collection, so they show and hide with it and need no driver.
- **Bone collections.** The rig's collections are built from the Core's (D7). Hair and accessory bones of later Outfits go in their own collections, from the Outfit tag `join_armatures` gives each bone (`kkbp_outfit`, D29). An empty, hidden `Custom` collection sits to the right of NSFW in the Rig Layers panel, for bones the user adds.
- **Hiding a layer keeps a bone active.** While the add-on is enabled, hiding a bone collection that holds the rig's active bone makes the next visible bone in the rig's order active (`active_bone.py`). Otherwise the sidebar's Transform panel disappears in the same click, the panels below it move up under the pressed button, and Blender misses the mouse release and goes on toggling layers as the mouse moves (issue #16).
- **Face rig** (`finish/face/`, [ADR 0058](../adr/0058-the-face-rig-drives-the-expression-keys-through-face-key-roles.md)). Controls on the face (blink, winks, brows, emote, mouth corners, jaw; the blink and lid controls also open the eyes wide upwards, ADR 0068), a board beside the head (look, mouth shape, lip moods, open moods, sliders, gag eyes, tears), a look-at target that drives the eye UV warps, and twelve emotion presets. Each control drives Face Key Roles, which the `record_face_keys` Step wrote on Body from the Game Profile. A role Body has no key for is left out. A key no control reaches gets a slider on the Face Properties bone, and so does the blink's eye key, added to its controls. One side's lid, brow and corner controls drive halves of the Game's keys. The game face bones go in the hidden `Face Tweak` collection. It runs after the feet are put on the floor, so its constraints see the grounded rig.
- **Body board** (`finish/body_board.py`, [ADR 0072](../adr/0072-the-body-without-clothes-key-undoes-what-clothes-do-to-the-body.md)). A small board like the face board sits beside the chest, parented to the upper chest, with up to two sliders. "Shape without clothes" drives the Body Without Clothes key (expression category `body`) from 0 to 1, when Body has it. "Show hidden skin" switches Force visibility from the game's value to 0 past its halfway point, on Body's skin material (Material Role `body`) and the outline made from it, which read it from a property on Body (`templates.read_from_objects`); it is there when the material's shader reads Force visibility (not Principled). Its frame, labels and sliders are in the NSFW collection, so they show with the NSFW bones. In SFW mode there is no board.
- **Feet on the floor.** The lowest visible vertex goes on the floor ([ADR 0027](../adr/0027-rigify-stands-the-lowest-vertex-on-the-floor.md)); the bones move as edit bones.
- IK stretch is off.

With SFW on, the rig has no crotch, anus or nipple controls: the Rigify Hook names the bones SFW removes (`SFW_REMOVES` in `metarig/types.py`) and builds the rig without their controls when they are gone. Any other named bone that is missing fails the Hook.

A change to the Hook is checked with the rig fingerprint (`run.py fingerprint`, in the [harness README](../../importer/tests/harness/README.md)).

### Separate Eyes (`separate_eyes.py`)

Moves the eye and eyebrow materials out of Body into new Parts with Part Roles `eyes` and `eyebrows`, in an `Eyes and Eyebrows <name>` Collection, parented to Body with their shape keys driven from Body's (D35, D60). The eyes Part takes the pupils, eye whites and eye lines: KK's and KKS's eyelines, and SVS's eyelash and eyelid materials. The Rigify eye UV-warp modifiers move with them. When it separates something, it also turns on the Cryptomatte Object and Material passes of every view layer of the scene, which the compositor needs to pick the Parts out; it never turns them off. The eyebrows Part's materials are drawn Dithered: Cryptomatte leaves out Blended materials, and KK's and KKS's eyebrows are Blended (SVS's are Dithered already).

### Sun (`sun.py`)

Gives the Character a sun lamp of its own, strength 2, a Part with Part Role `sun` in the Character's Collection (issue #10). Its light linking receiver collection is the Character's Collection, so it lights only that Character, Parts added later included. It is parented to the rig (the armature without Rigify), so it turns with the Character. Run again, it first removes the Character's sun.

### Low poly (`low_poly.py`)

Gives each `outfit` and `hair` Part a copy with about the preset's share of its faces (Light keeps 50%, Medium 25%, Strong 10%), for faster playback ([ADR 0059](../adr/0059-low-poly-copies-are-decimated-once-from-the-finished-parts.md)). A Collapse decimation, mirrored across X, is applied once at the rest pose. The copy keeps its weights and modifiers, shares its Part's materials, and loses the Outline modifier and the outline slots. Copies have Part Role `low_poly` and their Outfit, are named after their Part with ` low poly`, and go in a hidden `Low poly NN <name>` Collection that carries the Outfit's number, so showing it gives the body that Outfit's textures (ADR 0055). Alternate clothes get no copy. Run again (Run Hook), it first removes the Character's `low_poly` Parts. Bake leaves the copies out, and Export Prep removes them.

### Delete default scene (`default_scene.py`)

Deletes Blender's startup cube, camera and light when every other object in the file belongs to an imported Character (D47).

## Tools

The tools are modules in `importer/kkbp/tools/`, with their operators in `ui/tools.py`. Each one finds its Character from the active object, goes through Character, `ch.bundle()` and the templates module, and writes generated files into the Cache (D26).

| Tool | Module | What it does |
|---|---|---|
| Edit Material, with Cancel, Reset and Save | `edit_material.py`, `bake.py`, `kkbp/shading/` | Swaps a material for an editable one that rebuilds the game's colouring from the bundle's textures and colours, through the profile's `EDIT` tables (D37 to D41). Save bakes light and dark with Eevee, in a scene of its own, into the original Light Dark material (D44). The dark-texture and saturation maths is whole-array numpy with no `bpy` (D42). The templates made from KK's and KKS's shaders take Shown Colours unless the menu is Off; the panel labels it Shown colours or Saturate by the material's template (D70). SVS has its own templates (D46); its face's Save also bakes the face without its eyeshadow |
| Link Hair | `link_hair.py` | Puts every hair material of the object into edit and copies the active one's light and dark settings to them (D45) |
| Export Prep | `export_prep/` | Readies a Character without a rig for another program, in place, and makes it an Export-ready Character (ADR 0063): the joint corrections' rig, the outlines and the low poly copies come off; one module per target (VRM, VRChat, Unreal, Koikatsu, no change), built by Bone Role (VRChat merges every bone on the arms and legs but the next limb bone, for its IK; Unreal takes the Mannequin's names and shape, merging the game's pelvis and lower shins, and Save FBX file names its armature `Armature` while saving); simplification by Bone Group; an FBX exporter on the Character's Collection, writing to the bundle's `kkbp_blender_export/`, with every picture in its `fbx_textures/`. The import runs it for FBX export (the Export Prep Hook); the Tools panel runs it on an FK Character. Make Atlas makes the materials for export then, or later: atlases (D28), one per Outfit and Part type, or with No atlas (the default) a plain material each, which keeps the UVs and the KK materials so Make Atlas can still make an atlas, all plain Principled BSDFs so that the FBX exporter embeds the light and normal pictures (ADR 0050). Body mask picks the body atlas's alpha mask. At the bottom of the Tools panel, each export button shows only when it can run on the selected Character (`ui/tools.export_buttons`): Export Prep on an FK Character, Make Atlas until the atlas is made, and Save FBX file, which runs the Collection's Export All and opens the FBX's folder, on any Export-ready Character |
| The atlas | `kkbp/atlas/` | Export Prep's atlas: a layout and compositing part with no `bpy` (Pillow, tested with pytest) and a thin Blender part |
| Merge Weights | `merge_weights.py` | Gives the selected bones' weights to their parents and deletes the bones. In operator search, not on the panel |
| Import Animation, Snap IKs | `animation.py` | Puts a Koikatsu `.fbx` animation on the Rigify rig with KKBP's own retargeting, mapped by Bone Role (D34). The retargeting itself is public as `kkbp.retarget`, and the hips joint it turns the body about as `kkbp.hips_joint`. Snap IKs snaps the IK controls to the FK pose |
| Run Hook | `run_hook.py` | Runs any Hook on an imported Character, for example Rigify on one imported without it (D30) |
| Bulk Import | `bulk_import.py`, `bulk_import_script.py` | Imports every bundle folder in a folder, one background Blender each, through `kkbp.import_bundle`, and saves `<folder>.blend` (or `Error - <folder>.blend`) beside it (D36) |

The importer removes only what it made: it never purges the user's orphan data, and it leaves viewport shading and other UI state alone.

## How Hooks and tools find things

Nothing is found by an object, material, node, socket or image name.

### Objects and materials

| What | How it is found |
|---|---|
| The body, hair, clothes, alternate clothes, armature, rig, gag eyes, tears | `ch.body`, `ch.hairs`, `ch.outfits`, `ch.alt_outfits`, `ch.armature`, `ch.rig`, `ch.gag_eyes`, `ch.tears` |
| The low poly copies | `ch.parts("low_poly")` |
| The tongue | Body's faces with Material Role `tongue` |
| Face and body materials | Material Roles `face`, `body` |
| Eyelines and eyebrows | Material Roles `eyeline_upper` (else `eyelash`, SVS), `eyeline_shadow`, `eyeline_lower`, `eyebrow` |
| Eyes and eye whites | Material Roles `eye_l`, `eye_r`, `eye_white` |
| Glasses | Blend Mode `glasses` from the bundle |
| An edit material's texture group | the template's `copies`, named after the edit material ([ADR 0025](../adr/0025-edit-materials-copy-their-texture-group.md)) |
| Which edit template a material takes | the profile's `EDIT["templates"]`, by Material Role (D38) |

### Nodes, sockets and images

| What | How it is found |
|---|---|
| A material's shader variant | `templates.variant(m)`, changed with `templates.swap(m, variant)` |
| The light, dark, normal and alpha mask images | `templates.texture(m, "main", "light")`, `("main", "dark")`, `("normal")`, `("alpha_mask")`; slots `alpha_mask_bottom`, `permalight_mask` |
| Shader inputs | template params: `light`, `dark`, `light_alpha`, `force_visibility`, and per variant `fresnel`, `disable_permalight_mask`, `permalight_mask`, `sdf` (D18) |
| Whether a slot has an image | the slot holds an image tagged with the Character Key |
| The Outlines Hook's images (blank images, outline masks) | `outlines.blend`, through the Hook's asset description |
| The face cards' nodes and the eye white mask | role-named nodes in `face_cards.blend`, through its asset description; `tex.eye_white_mask` takes KK's or SVS's mask by the eye white's template ([ADR 0037](../adr/0037-svs-face-cards-use-the-eyelash-and-their-own-eye-white-mask.md)) |
| The bake's switches | the edit templates' params `toon_shading` and `use_normals` |
| The colour grade LUT (`Lut_TimeDay.png`) | `library.blend`, with the edit templates (extra `lut`) |
| An edit template's image slots | edit slots `main`, `color_mask`, `pattern_mask1`, … in the edit templates' descriptions |
| Pupil and highlight positions | the eye templates' `positions`, from the texture offsets and scales (D41) |

### Bones

Bones with a Bone Role are found by it. Bones without one are found by Bone Group and the bone tree where that is enough, and otherwise by exact name.

| Bones | How they are found |
|---|---|
| The body root (`cf_n_height`) | Role `body_root` |
| Hips, spine, chest, upper chest, neck, head | Roles `hips`, `spine`, `chest`, `upper_chest`, `neck`, `head` |
| Shoulders, arms, hands | Roles `left_shoulder`, `left_upper_arm`, `left_lower_arm`, `left_hand` (and right) |
| Legs, feet, toes | Roles `left_upper_leg`, `left_lower_leg`, `left_foot`, `left_toes` (and right) |
| Fingers | the 30 finger Roles |
| Eyes | Roles `left_eye`, `right_eye` |
| IK targets and poles | Roles `left_hand_ik`, `left_foot_ik`, `left_elbow_pole`, `left_knee_pole` (and right) |
| Tongue | Role `tongue_root` and its subtree: the chain is the single-child path, side bones by the sign of x |
| NSFW bones | Group `nsfw`; Better Penetration by its root's name (`cf_J_Vagina_root`) |
| Breasts | Roles `left_breast`, `right_breast` for `cf_j_bust01`; the rest by name |
| Eyebrows (for the eye controller) | Group `eyebrow`, with Roles `left_eye`, `right_eye` and `head` |
| The bones above the body root (Export Prep, Koikatsu target) | the bones between the skeleton root and `body_root` |

### Bones found by name

These have no Role, and no Group that marks only them. Each is written in the Hook that needs it (the Rigify Hook's `names.py`, the SFW Hook's own list) with a note saying why. They are an allowed exception to the rule above.

| Bones | Used by | Why by name |
|---|---|---|
| `cf_s_bust02`, `cf_j_bnip02root`, `cf_j_bnip02`, `cf_s_bnip01`, `cf_s_bnip025` (each side) | SFW, Rigify | The `breast` Group also holds the bust, and no Role marks a nipple |
| `cf_d_bust00`, `cf_j_bust02`, `03`, `cf_s_bust01`…`03` | Rigify | Only `cf_j_bust01` has a Role |
| `cf_j_siri`, `cf_s_siri`, `cf_d_siri` (butt) | Rigify | No Role or Group marks them |
| `cf_j_waist01`, `cf_j_waist02`, `cf_s_waist01`, `cf_s_waist02` | Rigify | No Role |
| `cf_d_sk_top`, `cf_d_sk_0N_00`, `cf_j_sk_0N_0M` (skirt) | Rigify | The rig needs each chain's place around the hips, which the game's index gives |
| `cf_s_index01`…`cf_s_little03`, `cf_s_thumb01`…`03` (SVS's finger weights, `names.game_finger_group`) | Rigify | No Role; their vertex groups give the fingertips (ADR 0045) |
| The joint-correction set: `cf_d_shoulder02`, `cf_d_arm01`…`03`, `cf_d_forearm02`, `cf_d_wrist`, `cf_d_hand`, `cf_s_elbo`, `cf_s_elboback`, `cf_s_forearm01`, `cf_d_siri`, `cf_d_thigh02`, `03`, `cf_s_leg`, `cf_d_kneeF`, `cf_s_kneeB`, `cf_s_leg01`, `cf_d_leg02`, `03`, `cf_s_waist02` (each side) | Rigify | They are what the game's own correction components move, and no Role or Group marks them |
| The deform bones: `cf_s_shoulder02`, `cf_s_arm01`…`03`, `cf_s_forearm01`, `02`, `cf_s_wrist`, `cf_s_hand`, `cf_s_thigh01`…`03`, `cf_s_leg01`…`03`, `cf_s_head`, `cf_s_neck`, `cf_s_spine01`…`03`, `cf_s_waist01` | Rigify | No Role |
| `cf_J_FaceUp_ty`, `cf_J_FaceBase` (head height, head mod) | Rigify | No Role |
| `a_n_heel` (heel) | Rigify | Group `helper` holds many others |
| `Eye Controller` | Rigify | Made by the Hook itself |
| `cf_J_MayuMid_s`, `cf_J_Mouth` (each side), `cf_J_MouthLow`, `cf_J_ChinTip_Base` | Rigify | Where the face rig's brow, mouth corner and jaw controls go; no Role marks them |

### Shape keys

Shape keys are found by Expression Name (`Eye Closed`, `Mouth Big A`), which is a display name matched by pattern position ([ADR 0004](../adr/0004-expression-names-are-display-names.md)). The SFW Hook removes `vagina.open` by its game name. The Body Without Clothes key is found by its expression category, `body`.
