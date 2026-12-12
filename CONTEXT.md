# KKBP

Exporters that capture a game Character into an Export Bundle, and a Blender importer that rebuilds the Character from that bundle.

## Language

### Games and characters

**Game**:
One supported Illusion title, identified by a fixed id: `KK`, `KKS` or `SVS`.
_Avoid_: prefix, game name

**Game Profile**:
The importer's data about one Game that cannot come from the bundle, such as which shader templates it uses; it may extend another Game's profile.
_Avoid_: game config, game mode

**Character**:
The in-game person being exported, including body, hair, face and every Outfit.
_Avoid_: model, chara

**Card**:
The game's own save file for a Character, a PNG with embedded data.
_Avoid_: character file

**Outfit**:
One complete set of clothing and accessories a Character can wear.
_Avoid_: coordinate, clothing set, costume

**Body Textures**:
The textures an Outfit puts on body materials, such as the alpha mask that hides the skin under its clothes. The body shows the Body Textures of the Outfit that is shown.
_Avoid_: outfit masks, cloth alpha

### The export contract

**Export Bundle**:
The folder an exporter writes for one Character, and the only thing the importer reads.
_Avoid_: export folder, import dir, output files

**Manifest**:
The file that identifies an Export Bundle: its Game, Schema Version, Exporter Version and contents.
_Avoid_: config, header

**Schema Version**:
The `major.minor` version of the Export Bundle contract; the only version that decides whether an importer accepts a bundle.
_Avoid_: format version

**KKBP Version**:
The release date, `YYYY.MM.DD`, shared by the importer and the exporters of one release. Blender's manifest and BepInEx hold it without leading zeros.
_Avoid_: importer version, build number

**Exporter Version**:
The KKBP Version of the exporter that wrote a bundle; informational only.
_Avoid_: plugin version

**Pass**:
One mesh capture within a bundle: the Body Pass, or one Outfit Pass per Outfit.
_Avoid_: coordinate pass

**Id**:
A stable identifier for a mesh, material or bone, unique among its kind within one Export Bundle and used for all matching between files.
_Avoid_: decorated name, alt name

**Texture Role**:
The meaning of a texture slot on a material (for example main, normal or alpha mask), drawn from a small closed set shared by every Game. A texture outside that set is known only by its Raw Property.
_Avoid_: suffix, texture type

**Raw Property**:
The game shader's own name for a material property or texture slot, as the Game defines it.
_Avoid_: shader prop name, texture slot

**Texture Variant**:
An exporter-produced alternative of one texture, such as its baked light or dark version, or either without the eyeshadow.
_Avoid_: pre_light, pre_dark

**Bone Role**:
What a bone is for, such as body root, head or left eye, written by the exporter and drawn from a closed set.
_Avoid_: bone type, landmark

**Bone Group**:
The broad kind of a bone, such as deform, skirt, hair or accessory, written by the exporter for every bone.
_Avoid_: bone layer, bone collection, bone category

**Joint Correction**:
The game's own movement of a correction bone, such as an elbow, knee or twist bone, worked out each frame from the pose of the limbs; its rules are in the Game Profile.
_Avoid_: joint driver, correction driver, helper bone

**Game Scale**:
A bone's accumulated scale in the game at capture, which the rest pose leaves out and the Joint Corrections need.
_Avoid_: lossy scale, bone scale

**Material Role**:
What a material is for, such as face, body, eyebrow or tears, written by the exporter and drawn from a closed set.
_Avoid_: material type

**Blend Mode**:
How a material lets the background show through: opaque, cutout, alpha or glasses, written by the exporter.
_Avoid_: alpha shader, transparency type

**Expression Name**:
The canonical English name of an expression shape key, shared by every Game, alongside the Game's own name. It is the display name used in Blender, prefixed by its category, such as `Eye Happy` or `Gag Heart Eyes`.
_Avoid_: translated name, shape key alias

**Face Key Role**:
What a control of the Rigify Hook's face rig drives, such as `blink`, `corner_down` or `vowel_o`. The Game Profile maps each to an Expression Name, or to a weighted mix of them; the `record_face_keys` Step writes the roles onto Body for the Hook (ADR 0058).
_Avoid_: expression slot, face channel

**Look Correction**:
How the game's face controller lowers the eyelids below the eyes' maximum open rate as the eyes look down or to the side, and on KK and KKS a little even looking straight ahead. The eye patterns are baked at the straight-ahead openness it gives (ADR 0066).
_Avoid_: eye open correction, lid offset

**Body Without Clothes**:
The Body shape key that shows the body as the game draws it with every clothes slot off, undoing what mods such as Pushup do to the body under clothes. Its expression category is `body`; the Rigify Hook drives it from the body board (ADR 0072).
_Avoid_: pushup key, naked key, bare key

**Gag Eyes Key**:
The one shape key, `Gag eyes`, that shows the gag expression picked on the gag eyes' `Gag expression` dropdown. It replaces the gag expressions' own keys; an expression whose shape differs from the shared one has a driven correction key beside it, such as `Gag eyes (Fiery Eyes)` (ADR 0042).
_Avoid_: gag slider, combined gag key

**Game Extension**:
The part of an Export Bundle holding data only one Game has, kept apart from the shared core.
_Avoid_: game-specific fields

**Create Material**:
The game material that composites a KK or KKS material's main texture from a base texture, masks and the Character's colours.
_Avoid_: matCreate, create texture

**Game Shader Model**:
A numpy model of one of a Game's shaders as the exporter bakes it, in `importer/tools/game_shaders/models.py`, checked against the Golden Samples; the specification an edit template's node groups follow (ADR 0041).
_Avoid_: shader recreation, approximation

**Maker Light**:
The light and global shading values a Game's shader bakes its light and dark textures with (the light term, the ambient colour and strength, the shadow floor), fitted to the Golden Samples (`models.KK`, `models.KKS`). The edit templates default to KK's; a Game Profile sets another shader's own (ADR 0041).
_Avoid_: scene light, lighting preset

**Shown Colour**:
A colour as an edit template shows it, lit on a white texture: the game's colour put through the maker camera's colour grade. KK's and KKS's templates made from the games' shaders take their drawn colours as Shown Colours unless Edit Material's Shown colours menu is Off, so a colour picked with the eyedropper is the one that shows, and ungrade them in nodes (ADR 0056).
_Avoid_: actual colour, display colour, saturated colour

### Exporting

**Vertex Copy**:
One of the vertices a mesh holds at one place because their corners differ, at a UV seam or a hard edge. The Exporter Core finds them where the mesh stores them, not where physics leaves them (ADR 0052), gives each group of copies one position, weights and shape keys, and the Core Import welds them into one vertex.
_Avoid_: double, duplicate vertex, seam

**Skin Matrix**:
A bone's pose at capture times its bind pose: what takes a mesh's own vertices to where the game draws them. The adapters make each left and right pair's mirror images before they skin a mesh (ADR 0048).
_Avoid_: bone matrix, bind matrix

**Exporter Core**:
The game-independent part shared by every exporter, which turns captured data into an Export Bundle.
_Avoid_: builder, PmxBuilder, shared lib

**Game Adapter**:
The part of an exporter that reads one Game's Character and hands its data to the Exporter Core.
_Avoid_: game plugin, game layer

### Importing

**Core Import**:
The built-in work that rebuilds a Character in Blender from an Export Bundle, finished before any Hook runs.
_Avoid_: main import, base import

**Step**:
One built-in unit of work within the Core Import.
_Avoid_: operation, stage, phase

**Hook**:
A script that runs after the Core Import, either built-in (such as Rigify conversion) or supplied by a user or another add-on.
_Avoid_: post operation, plugin, callback

**Setup**:
What the panel's Pillow buttons do once, before the first import: install Pillow, then turn Blender's Rigify add-on on and keep it on in Preferences (ADR 0073).
_Avoid_: setup step, install step

**Import Option**:
A setting declared by a Step or Hook that changes how a Character is imported.
_Avoid_: preference, panel setting

**Character Key**:
The unique identifier given to a Character when it is imported into Blender, carried by every one of its Parts.
_Avoid_: character name, character id

**Part**:
One Blender object belonging to an imported Character.
_Avoid_: piece, component, child

**Part Role**:
What a Part is for, such as body, hair, outfit or armature, drawn from a closed set.
_Avoid_: object type, flag, tag

**NSFW Part**:
The Part with Part Role `nsfw`: the NSFW meshes the game shows apart from the body, such as a male Character's, marked `nsfw` in the Body Pass. It sits alone in a hidden NSFW Collection, and SFW deletes both (ADR 0074).
_Avoid_: dick mesh, son, dankon

**Low Poly Copy**:
A copy of an Outfit's clothes or hair with fewer faces and no outline, made by the Low poly Hook for faster playback, with Part Role `low_poly` and its Outfit (ADR 0059).
_Avoid_: LOD, proxy mesh, decimated mesh

**Export-ready Character**:
A Character that Export Prep has readied for another program, in place: imported for FBX export, or an FK Character Export Prep ran on. Its skeleton is named and simplified for a target, and its materials become plain ones once its atlas is made (ADR 0063).
_Avoid_: exportable model, export copy, prepped model

**Material Template**:
A KKBP shader material from the built-in library that bundle materials are rebuilt from.
_Avoid_: shader template, template material

**Template Description**:
The statement of which Texture Roles and named parameters a Material Template accepts, and where they connect inside it.
_Avoid_: template mapping, node map

**Template Set**:
The Material Templates a Game uses and the rules for choosing one per material; it may extend another set.
_Avoid_: shader set

**Cache**:
Files the importer derives from an Export Bundle and stores in its `kkbp_cache/` folder, never written by an exporter. The folder is visible on purpose (ADR 0030).
_Avoid_: baked files folder

### Testing

**Sample Card**:
One of the three Cards, one per Game, that the Golden Samples are exported from; kept in the repository.
_Avoid_: test card, input card

**Golden Sample**:
The Export Bundle of one Sample Card, made on each developer's own machine and never committed, that the tests check and import (ADR 0031).
_Avoid_: golden copy, sample export, reference bundle

**Rig Fingerprint**:
Everything the Rigify Hook makes, recorded from one import of a Golden Sample: the metarig and the generated rig with every bone, constraint, driver and Rigify setting, the meshes' vertex groups and shape keys, and the widgets. Compared against a baseline taken before a change, to show the change leaves the rig as it was (`run.py fingerprint`, ADR 0043).
_Avoid_: rig snapshot (the snapshots are the importer's committed scene summaries)
