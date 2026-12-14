# Installing

KKBP is two downloads from the release page: the exporter for the game (`kkbp-exporters-<version>.zip`) and the importer for Blender (`kkbp-<version>.zip`).

## What you need

- Koikatsu, Koikatsu Sunshine or Summer Vacation Scramble, with BepInEx. HF Patch installs BepInEx.
- Blender 5.2 or newer.
- An internet connection the first time, for Blender to download Pillow.

## The exporter

1. Close the game.
2. Open `kkbp-exporters-<version>.zip`. It has one folder per game.
3. Open your game's folder in the zip and copy the BepInEx folder inside it (`BepinEx` for Koikatsu and Koikatsu Sunshine, as HF Patch names it, `BepInEx` for Summer Vacation Scramble).
4. Paste it into the game's main folder, the one with the game's `.exe`. Accept the prompt to merge folders.

| Game | Folder in the zip | The BepInEx folder in it | The game's main folder has |
|---|---|---|---|
| Koikatsu | `Koikatsu` | `BepinEx` | `Koikatu.exe` |
| Koikatsu Sunshine | `Koikatsu Sunshine` | `BepinEx` | `KoikatsuSunshine.exe` |
| Summer Vacation Scramble | `Summer Vacation Scramble` | `BepInEx` | `SamabakeScramble.exe` |

The exporter is now in `BepinEx/plugins/KKBP/` (Koikatsu, Koikatsu Sunshine) or `BepInEx/plugins/KKBP/` (Summer Vacation Scramble) in the game's folder.

On Linux, folder names are case-sensitive: check that the game has only one BepInEx folder afterwards. If an older zip left a second one beside it (`BepInEx` next to `BepinEx`), move its `plugins/KKBP` into the game's own and delete it.

![The zip's three game folders beside a game's main folder](images/installing/exporter-zip.jpg)

## The importer

1. In Blender, open Edit > Preferences > Add-ons.
2. Open the menu at the top right and choose Install from Disk.
3. Pick `kkbp-<version>.zip`. Don't unzip it.
4. Close Preferences, press N in the 3D viewport and open the KKBP tab.
5. The panel says "Pillow is required". Click Download Pillow and wait a moment. The Import Export Bundle button then appears. This also turns on Blender's Rigify add-on, which KKBP uses for its control rig, and saves it in your Preferences.

![The Add-ons menu with Install from Disk](images/installing/install-from-disk.jpg)

![The KKBP tab before and after Download Pillow](images/installing/install-pillow.jpg)

Pillow is an image library KKBP uses for its texture atlases. On a computer with no internet connection, download the Pillow wheel (`.whl`) for your Blender's Python and system on another computer, and click Install Pillow from local file, under Download Pillow.

## Updating

- **Exporter:** close the game and repeat the exporter steps, replacing the old file.
- **Importer:** install the new zip with Install from Disk, then restart Blender. If the panel asks for Pillow again, click Download Pillow again.

An export made by an older exporter still imports as long as the importer supports its format; the importer says so when it doesn't.

## Removing

- **Exporter:** delete `plugins/KKBP/` from the game's BepInEx folder.
- **Importer:** in Preferences > Add-ons, open KKBP's menu and choose Uninstall.
