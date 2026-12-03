"""The Import for option (`armature`) and the Export-ready Character (ADR 0063).

One choice picks what a Character is imported for: Rigify for animating in Blender, FBX export,
which runs Export Prep in the import, or the plain FK armature. It is the switch of both the Rigify
Hook and the Export Prep Hook. A Character Export Prep has run on is an Export-ready Character; its
armature records the target and, once its materials are made for export, the atlas mode."""

from __future__ import annotations

from .pipeline.options import Option

RIGIFY, FBX_EXPORT, FK = "rigify", "fbx_export", "fk"
ARMATURE = Option(
    "armature", str, RIGIFY, "Import for",
    description="What the Character is for: animating in Blender, or another program",
    choices=((RIGIFY, "Blender (Rigify)", "A Rigify control rig, for animating in Blender"),
             (FBX_EXPORT, "FBX export", "The game's skeleton, named and simplified for another program, "
                                            "with an atlas and an FBX exporter on its Collection"),
             (FK, "Blender (FK armature)", "The game's skeleton as a plain armature")))

# The built-in Hooks that don't run for FBX export, and whose options the panel hides then: an
# Export-ready Character keeps the KK shaders until its atlas, has no outlines, no low poly copies,
# and none of the Blender-only extras (separate eye objects for the compositor, face cards, a sun).
NOT_FOR_FBX_EXPORT = ("Convert shaders", "Outlines", "Face cards", "Separate Eyes", "Low poly", "Sun")

# On the armature of an Export-ready Character: the Export Prep target, and the atlas mode once its
# materials are made for export.
TARGET = "kkbp_export_target"
ATLASED = "kkbp_atlased"


def migrate_defaults(values: dict) -> dict:
    """Saved option values with the old switches turned into today's: `use_rigify` into the Armature
    choice, and the `separation_type` choice into the Separate clothing switch."""
    values = dict(values)
    old = values.pop("use_rigify", None)
    if isinstance(old, bool) and ARMATURE.name not in values:
        values[ARMATURE.name] = RIGIFY if old else FK
    old = values.pop("separation_type", None)
    if isinstance(old, str) and "separate_clothing" not in values:
        values["separate_clothing"] = old == "by_material"
    return values


def for_fbx_export(options) -> bool:
    return ARMATURE.name in options and options[ARMATURE.name] == FBX_EXPORT


def is_ready(ch) -> bool:
    """Whether Export Prep has run on the Character."""
    return ch.armature is not None and TARGET in ch.armature


def is_atlased(ch) -> bool:
    """Whether the Character's materials are made for export (an atlas, or "No atlas")."""
    return ch.armature is not None and ATLASED in ch.armature
