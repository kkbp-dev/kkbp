# Exporting

The exporter saves the character in the game's maker to a folder, which the importer reads.

## Exporting a character

1. Start the game, open the character maker and load the character. What you see in the maker is what is exported, so change the hair or outfit first if you want to.
2. Open the exporter window:
   - Koikatsu and Koikatsu Sunshine: tick "Show KKBP Exporter" in the maker's sidebar.
   - Summer Vacation Scramble: press Ctrl+Tab. Press it again to hide the window.
3. Set the options.
4. Click Export Model for KKBP. The game freezes while it works, for up to a few minutes.

![The exporter window in the Koikatsu maker](images/exporting/window.jpg)

## Options

All five are off to begin with.

| Option | What it does | When to use it |
|---|---|---|
| Export All Outfits | Exports every outfit on the card. Off, only the outfit being worn is exported | Whenever you want 🙂|
| Export Variations | Also exports the half-off versions of the clothes, such as an unbuttoned shirt. The export is larger | Whenever you want 🙂 |
| Freeze Current Pose | Keeps the pose the character is in. Off, the character is exported in a T-pose | 3D printing, still renders, etc |
| Freeze Shape Keys | Bakes the facial expression the maker shows into the mesh. Gag eyes (such as heart or swirl eyes) can't be frozen: the export stops and asks for another eye pattern | 3D printing, still renders, etc |
| Disable Physics | Exports the hair and skirt in their neutral shape. Off, the exporter waits two seconds for them to settle under gravity | Good when you want to apply blender physics or game engine physics to these bones. Also good if you plan on re-weighting or re-rigging the character|

## Exporting a folder of cards

1. Click "Export every card in a folder…". A folder browser opens in the window, starting at the game's `UserData/chara` folder, or at the folder you last exported.
2. Go to the folder and click Export them.

Each `.png` directly in the folder is loaded into the maker in name order and exported with the window's options, one export each. A file that isn't a character card (an outfit card, a plain picture) is skipped. The window shows the progress ("Card 3 of 12"), and Stop after this card ends the batch early. At the end it shows how many exported and how many failed; the BepInEx log names each failure. The last card stays loaded in the maker.

![The folder browser with the Export them button](images/exporting/batch.jpg)

## What an export holds

Exports go to `KKBP Exports` in the game's main folder. Each is a folder named with the date, the time and the character's name, such as `20261030154424_Haruno Chika`:

| File or folder | Contents |
|---|---|
| `manifest.json` | Identifies the export. This is the file Blender asks for |
| `.glb` files, `outfits/` | The body's meshes, and each outfit's |
| `textures/` | The textures |
| `kkbp_cache/` | Made by the importer, not the exporter: its log and the images it generates. Deleting it is always safe |
| `kkbp_blender_export/` | Made by the importer's [Export Prep](export-prep.md): the FBX for another program, and in `fbx_textures/` inside it the atlas pictures. It isn't made again, so don't delete it while you need them |

To export somewhere else, set "Output folder" in the plugin's BepInEx settings.

Keep the export folder after importing: [Edit Material](edit-material.md) and [Export Prep](export-prep.md) read it again. If you move the export folder and the plugin needs it for an operation, it'll ask you to link it again.
