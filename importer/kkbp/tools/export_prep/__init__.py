"""Export prep: readies a Character for another program, in place, and makes it an Export-ready
Character (legacy exportprep.py, D26, D28, ADR 0063). One module per target; they share common.py.
The atlas (atlas.py) can be made in the same run or later, with Make Atlas.

The import runs it for FBX export (builtin/export_prep.py); the Tools panel runs it on a Character
imported with the FK armature. A Character with a Rigify rig can't be readied: it is imported again
for FBX export."""

from __future__ import annotations

from ... import joint_corrections
from ...character import CharacterError
from ...export_ready import ATLASED, TARGET, is_atlased, is_ready
from . import atlas, common, koikatsu, no_change, unreal, vrc, vrm

TARGETS = {
    "vrm": ("VRM", vrm),
    "vrc": ("VRChat", vrc),
    "unreal": ("Unreal", unreal),
    "koikatsu": ("Koikatsu", koikatsu),
    "no_change": ("No change", no_change),
}
SIMPLIFY = (("very_simple", "Very simple", "Merges the deform details, the face and the tongue into their parents"),
            ("simple", "Simple", "Merges the helper bones only"),
            ("none", "No change", "Keeps every bone"))
ATLAS = (("atlas", "Atlas", "One atlas each for the light, dark and normal textures"),
         ("skip_eyes", "Atlas without the eyes", "As Atlas, with the eyes keeping their own textures"),
         ("all_textures", "Atlas of every texture", "As Atlas, with the detail, alpha and colour masks too"),
         ("none", "No atlas", "Each material gets a plain material with its own light and normal textures. Make Atlas "
                              "can still make an atlas later"))
LATER = (("later", "Later", "Keeps the KK shaders, so colours can still be changed; Make Atlas in the Tools "
                            "panel makes the materials for export"),)
BODY_MASK = (("shown", "Shown outfit", "The body atlas hides the skin under the shown outfit's clothes"),
             ("none", "None", "The body atlas shows the skin everywhere"),
             ("every", "Every outfit", "As Shown outfit, and a body atlas for each outfit is saved as a picture "
                                       "beside the FBX, to swap in"))
# The largest atlas the user can pick, in pixels a side: many targets cap textures at 4096 or 8192, and a
# 16384 px RGBA atlas takes 1 GB to paint.
ATLAS_SIZES = (2048, 4096, 8192, 16384)
DEFAULT_ATLAS_SIZE = 8192
# The pictures' folder inside `kkbp_blender_export/`, beside the FBX. The FBX embeds the ones its
# materials show, so another program doesn't need them next to it.
TEXTURES = "fbx_textures"


def cant_prep(ch) -> str | None:
    """Why Export Prep can't run on the Character, or None."""
    if ch.rig is not None:
        return "Import the character again for FBX export to export it"
    if ch.armature is None:
        return f"{ch.name} has no armature"
    if is_ready(ch):
        return "Export Prep has already run on this character"
    return None


def cant_atlas(ch) -> str | None:
    """Why Make Atlas can't run on the Character, or None."""
    if ch.armature is None or not is_ready(ch):
        return "Run Export Prep first"
    if is_atlased(ch) and ch.armature[ATLASED] != "none":
        return "Already atlased"
    return None


def prep(ch, target: str, simplify: str, atlas_mode: str, log=print, max_atlas: int | None = DEFAULT_ATLAS_SIZE,
         body_mask: str = "shown", bundle=None):
    """Readies the Character for `target` in place: takes off the joint corrections' rig, the outlines and
    the low poly copies, names and simplifies the bones, puts an FBX exporter on its Collection, and,
    unless `atlas_mode` is "later", makes its materials for export (`make_atlas`). Returns the Collection."""
    reason = cant_prep(ch)
    if reason:
        raise CharacterError(reason)
    bundle = bundle or ch.bundle()
    skeleton = bundle.skeleton
    armature = ch.armature
    # The correction bones stay, as plain bones: their constraints and drivers don't survive an FBX.
    joint_corrections.remove(armature)
    armature.pop(joint_corrections.STASH, None)
    common.remove_outlines(ch)
    removed = common.remove_low_poly(ch)
    if removed:
        log(f"Removed {removed} low poly copies")
    _, module = TARGETS[target]
    if target in ("unreal", "koikatsu"):
        module.prepare(ch, skeleton, log)
    merged = common.simplify(ch, skeleton, simplify)
    log(f"Merged {merged} bones")
    if target not in ("unreal", "koikatsu"):
        module.prepare(ch, skeleton, log)
    armature[TARGET] = target
    collection = ch.collection
    folder = bundle.blender_export_dir()
    if not collection.exporters:
        common.fbx_exporter(collection, str(folder / f"{atlas._safe(ch.name)}.fbx"))
    if atlas_mode != "later":
        make_atlas(ch, atlas_mode, log, max_atlas, body_mask, bundle)
    return collection


def make_atlas(ch, atlas_mode: str, log=print, max_atlas: int | None = DEFAULT_ATLAS_SIZE, body_mask: str = "shown",
               bundle=None):
    """Makes an Export-ready Character's materials for export: atlases, or with "none" a plain material
    each. After an atlas the KK materials are gone, so it runs once; after "none" they are kept, and
    it puts them back and runs again. The pictures go in the bundle's
    `kkbp_blender_export/fbx_textures/`; those the materials show are packed into the .blend too. An atlas wider
    than `max_atlas` pixels is split into several, with nothing scaled down; None means no limit."""
    reason = cant_atlas(ch)
    if reason:
        raise CharacterError(reason)
    bundle = bundle or ch.bundle()
    if is_atlased(ch):  # "none" ran: its plain materials give way to the KK materials it kept
        atlas.restore(ch)
    atlas.build(ch, atlas_mode, bundle.blender_export_dir() / TEXTURES, log, max_atlas, body_mask)
    ch.armature[ATLASED] = atlas_mode
