"""The Core Import: every built-in Step, in running order, with its Game list.

The reading order is the running order. An empty Game list runs on every Game; a non-empty one
runs only on the Games it names. Steps never check ctx.game: Game differences come from these
lists, the Game Profile (ctx.profile) and the bundle's Roles, Groups and Names.
"""

from .. import joint_corrections
from ..steps import armature, asset, gag, materials, mesh, symmetry, welds
from .step import Step

STEPS: list[Step] = [
    Step(mesh.load_passes),
    Step(armature.join_armatures),
    Step(mesh.rename_uv_maps),
    Step(mesh.merge_rigged_tongue),
    Step(welds.weld_copies),
    Step(symmetry.snap_to_symmetry),
    Step(mesh.rest_on_eye_default),
    Step(mesh.build_parts),
    Step(welds.weld_neck),
    Step(mesh.add_tear_controls),
    Step(gag.combine_gag_keys),
    Step(mesh.order_material_slots),
    Step(mesh.draw_eye_whites_before_eyes, games=["KK", "KKS"]),
    Step(mesh.order_shape_keys),
    Step(mesh.record_face_keys),
    Step(mesh.link_expression_keys),
    Step(mesh.drive_showing_keys),
    Step(mesh.move_eyelids_forward, games=["SVS"]),
    Step(mesh.move_upper_eyeline_forward),
    Step(mesh.draw_face_parts_in_front),
    Step(armature.trim_skeleton),
    Step(armature.set_bone_tails_and_roll),
    Step(armature.bend_limbs_for_ik),
    Step(armature.orient_fingers_and_legs, games=["KK", "KKS"]),
    Step(armature.sort_bone_collections),
    Step(joint_corrections.add_joint_corrections),
    Step(materials.apply_templates),
    Step(materials.apply_outfit_body_textures),
    Step(gag.drive_frames),
    Step(gag.drive_gag_eyes),
    Step(materials.drive_material_changes),
    Step(materials.set_viewport_colors),
    Step(mesh.arrange_collections),
    Step(asset.mark_asset),
    Step(materials.set_view_transform),
]

# The built-in Hooks (builtin/) by name, in the fixed order they run after the Core Import.
# SFW comes before Rigify so the rig is built without the bones it deletes. Separate Eyes comes after
# Rigify so the new Parts are made on the finished rig. Export Prep runs instead of Rigify (they share
# the Armature switch), after every Hook that changes the meshes it renames bones and atlases on. Low poly copies the finished clothes and hair,
# so it comes after every Hook that changes them. Delete default scene runs last, once every object
# the other Hooks add is in the file.
BUILTIN_HOOKS: list[str] = [
    "Convert shaders",
    "Separate Clothing",
    "Outlines",
    "Face cards",
    "SFW",
    "Rigify",
    "Separate Eyes",
    "Export Prep",
    "Low poly",
    "Sun",
    "Delete default scene",
]
