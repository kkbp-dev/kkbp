"""Import Animation: puts a Koikatsu FBX animation on the Character's Rigify rig, and IK snap (legacy
importanimation, D34). KKBP retargets on its own: the FBX's bones carry the game's names, which are
the bundle's bone Ids, so each rig control is found from a Bone Role (or, for bones no Role marks,
the game name), with no retargeting add-on.

Each frame, every mapped control takes its source bone's change of world rotation from its rest
pose, applied to the control's own rest, so each deform bone turns as the game bone does. The torso
also moves the game's hips joint as the source moves its hips, scaled by the ratio of the two hips'
heights: the Rigify Hook's torso control sits below that joint, and turning the body about the
control instead shifted a lying Character by several centimetres (ADR 0065). Controls are posed
parents first, with one or two scene updates a frame (`_pose_at_once`), and the Character's meshes
are kept out of the evaluation meanwhile.
"""

from __future__ import annotations

import math
from collections import defaultdict
from contextlib import contextmanager
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

from .. import compat
from ..bone_names import ROLE_NAMES
from ..character import RIGIFY_ORIGINAL_PREFIX

FBX_SCALE = 96  # the legacy import's global scale for the game's FBX animations
# Bone Role -> the rig control it drives. FK controls are the legacy rig names plus "_fk".
_FK = ("spine", "chest", "upper_chest", "upper_arm", "lower_arm", "hand", "upper_leg", "lower_leg", "foot", "toes")
_FINGERS = [r for r in ROLE_NAMES if any(f in r for f in ("thumb", "index", "middle", "ring", "little"))]
ROLE_TARGETS = {
    "hips": "torso", "neck": "neck", "head": "head",
    **{r: f"{ROLE_NAMES[r]}_fk" for r in ROLE_NAMES if r.split("_", 1)[-1] in _FK or r in ("spine", "chest", "upper_chest")},
    **{f"{s}_shoulder": ROLE_NAMES[f"{s}_shoulder"] for s in ("left", "right")},
    **{r: ROLE_NAMES[r] for r in _FINGERS},
    "left_breast": "Left Breast handle", "right_breast": "Right Breast handle",
}
# Game bones no Bone Role marks, and the rig control each drives (the legacy retargeting list's).
NAME_TARGETS = {
    "cf_j_waist01": "Hips_fk", "cf_j_waist02": "cf_j_waist02", "cf_j_kokan": "cf_j_kokan", "cf_j_ana": "cf_j_ana",
    "cf_d_bust00": "Breasts handle", "cf_j_siri_L": "Left Buttock handle", "cf_j_siri_R": "Right Buttock handle",
    **{f"cf_j_{b}_{s}": f"cf_j_{b}_{s}" for s in "LR" for b in ("bust02", "bust03", "bnip02root", "bnip02")},
}
ARM_STRETCH = 1.05  # the legacy option: arms 5% longer look closer to the game in some poses
LIMBS = ("Left arm", "Right arm", "Left leg", "Right leg")
# How far a control may end from its goal before the frame is posed again level by level.
ROTATION_TOLERANCE = 1e-3  # radians
LOCATION_TOLERANCE = 1e-5  # metres


def pairs(skeleton, source, rig) -> list[tuple[str, str]]:
    """(source bone, rig control) for every mapping both armatures have, parents first."""
    by_role = {b.role: b.id for b in skeleton.bones if b.role}
    found = [(by_role[r], t) for r, t in ROLE_TARGETS.items() if r in by_role]
    found += list(NAME_TARGETS.items())
    found = [(s, t) for s, t in found if s in source.pose.bones and t in rig.pose.bones]
    return sorted(found, key=lambda p: _depth(rig.data.bones[p[1]]))


def import_animation(ch, path, stretch_arms: bool = True, log=print):
    """Retargets the FBX animation at `path` onto the Character's rig as a new action, and sets the
    scene's frame range to it; returns the action."""
    if ch.rig is None:
        raise ValueError(f"{ch.name} has no Rigify rig; import the animation onto a Character with Rigify")
    imported = compat.import_fbx(path, FBX_SCALE)
    source = next((o for o in imported if o.type == "ARMATURE"), None)
    try:
        if source is None or source.animation_data is None or source.animation_data.action is None:
            raise ValueError(f"{Path(path).name} has no armature animation")
        action = retarget(ch, source, _name(path), stretch_arms, log)
    finally:
        compat.remove_imported(imported)
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = (int(round(f)) for f in action.frame_range)
    return action


def retarget(ch, source, name: str | None = None, stretch_arms: bool = False, log=None):
    """Puts the animation of `source` on the Character's Rigify rig as a new action, the rig's active
    action, keyed on every frame of the source action's frame range; returns it. Public: kkbp.retarget.

    `source` is an armature object whose bones carry the game's names (the bundle's bone Ids) and
    stand in the game's rest pose; whatever made it, a game FBX or a script, and whether or not its
    bones have parents. Only its bones that the rig follows are read. The limbs are switched to FK.
    Both armatures must be evaluated by the scene: in the view layer, and not disabled in viewports
    (the eye icon may hide them). `stretch_arms` keys the arms 5% longer, as the legacy importer
    did."""
    rig = ch.rig
    if rig is None:
        raise ValueError(f"{ch.name} has no Rigify rig; retarget onto a Character with Rigify")
    if source is None or source.type != "ARMATURE" or source.animation_data is None \
            or source.animation_data.action is None:
        raise ValueError(f"{getattr(source, 'name', source)} is not an armature with an animation")
    for obj in (rig, source):
        if not _evaluated(obj):
            raise ValueError(f"{obj.name} isn't evaluated by the scene: put it in the view layer and enable it "
                             "in viewports before retargeting")
    log = log or (lambda message: None)
    mapping = pairs(ch.bundle().skeleton, source, rig)
    if not mapping:
        raise ValueError(f"{source.name} has no bone that {ch.name}'s rig follows")
    log(f"{len(mapping)} rig controls follow the animation")
    with _meshes_set_aside(ch):
        action, slow = _retarget(rig, source, mapping, name or source.animation_data.action.name, stretch_arms,
                                 hips_joint(ch))
    if slow:
        log(f"{slow} frames were posed the slower way, one update for each bone depth")
    return action


def ik_snap(rig):
    """Snaps the IK controls of the four limbs to their FK pose, then switches the limbs to IK
    (legacy ik_snap)."""
    for side in ("Left", "Right"):
        compat.rigify_ik_to_fk(
            rig, prop_bone=f"{side} arm_parent", fk_bones=f'["{side} arm_fk", "{side} elbow_fk", "{side} wrist_fk"]',
            ik_bones=f'["{side} arm_ik", "MCH-{side} elbow_ik", "MCH-{side} arm_ik_target"]',
            ctrl_bones=f'["{side} arm_ik", "{side} arm_ik_target", "{side} wrist_ik"]', tail_bones="[]",
            extra_ctrls=f'["{side} wrist_ik_wrist"]')
        compat.rigify_ik_to_fk(
            rig, prop_bone=f"{side} leg_parent",
            fk_bones=f'["{side} leg_fk", "{side} knee_fk", "{side} ankle_fk", "{side} toe_fk"]',
            ik_bones=f'["{side} leg_ik", "MCH-{side} knee_ik", "MCH-{side} leg_ik_target"]',
            ctrl_bones=f'["{side} leg_ik", "{side} leg_ik_target", "{side} ankle_ik"]', tail_bones=f'["{side} toe_ik"]',
            extra_ctrls=f'["{side} ankle_heel_ik", "{side} ankle_spin_ik"]')
    for limb in LIMBS:
        rig.pose.bones[f"{limb}_parent"]["IK_FK"] = 0


def hips_joint(ch):
    """Where the game's hips joint is in the space of the Character's rig at rest, or None. Public:
    kkbp.hips_joint.

    Neither the rig's torso control nor its Hips bone is at the joint, and the Rigify Hook moves every
    bone when it stands the rig on the floor (ADR 0027). So this is the bundle's rest position of the
    `hips` bone, moved by the median offset between the bundle's rest positions and the rig's own
    copies of the same bones, most of which the Rigify Hook doesn't move."""
    rig = ch.rig
    skeleton = ch.bundle().skeleton
    hips = skeleton.by_role("hips")
    if rig is None or hips is None:
        return None
    game = game_heads(skeleton)
    offsets = [b.head_local - game[b["id"]] for b in rig.data.bones
               if b.get("id") in game and b.name in (RIGIFY_ORIGINAL_PREFIX + b["id"], b["id"])]
    if not offsets:
        return None
    middle = len(offsets) // 2
    return game[hips.id] + Vector([sorted(o[i] for o in offsets)[middle] for i in range(3)])


def game_heads(skeleton) -> dict:
    """Bundle Id -> the bone's rest position in Blender's space, from skeleton.json's local
    translations and rotations (glTF space, no scale: ADR 0008)."""
    by_id = {b.id: b for b in skeleton.bones}
    rotation, position = {}, {}

    def place(bone_id):
        if bone_id in position:
            return
        b = by_id[bone_id]
        x, y, z, w = b.rotation
        local, offset = Quaternion((w, x, y, z)), Vector(b.translation)
        if b.parent in by_id:
            place(b.parent)
            rotation[bone_id] = rotation[b.parent] @ local
            position[bone_id] = position[b.parent] + rotation[b.parent] @ offset
        else:
            rotation[bone_id], position[bone_id] = local, offset

    for b in skeleton.bones:
        place(b.id)
    return {i: Vector((p.x, -p.z, p.y)) for i, p in position.items()}


def _evaluated(obj) -> bool:
    """Whether the scene evaluates `obj`, so that setting its pose updates its bones: it is in the view
    layer, and neither it nor every path of Collections to it is disabled in viewports. Hidden with the
    eye icon, it is still evaluated."""
    if obj.name not in bpy.context.view_layer.objects or obj.hide_viewport:
        return False
    scene = bpy.context.scene
    parents = defaultdict(list)
    for parent in (scene.collection, *scene.collection.children_recursive):
        for child in parent.children:
            parents[child].append(parent)

    def enabled(collection):
        if collection.hide_viewport:
            return False
        return collection == scene.collection or any(enabled(p) for p in parents[collection])

    return any(enabled(c) for c in obj.users_collection)


@contextmanager
def _meshes_set_aside(ch):
    """Keeps the Character's meshes out of the scene's evaluation while the retarget poses the rig: every
    update would otherwise deform all of them again, which was nearly all of its time."""
    hidden = [o for o in ch.parts() if o.type == "MESH" and not o.hide_viewport]
    for obj in hidden:
        obj.hide_viewport = True
    try:
        yield
    finally:
        for obj in hidden:
            obj.hide_viewport = False


def _retarget(rig, source, mapping, name, stretch_arms, joint=None):
    """The new action, and how many frames had to be posed level by level. `joint` is where the
    game's hips joint is in the rig's space (`hips_joint`); without one, the torso control stands in."""
    scene = bpy.context.scene
    start, end = (int(round(f)) for f in source.animation_data.action.frame_range)
    for limb in LIMBS:  # FK, as the animation drives the FK controls
        rig.pose.bones[f"{limb}_parent"]["IK_FK"] = 1
    rig.pose.bones["torso"]["neck_follow"] = 1.0
    rig.pose.bones["torso"]["head_follow"] = 1.0
    for bone in rig.pose.bones:
        bone.matrix_basis = Matrix()
    bpy.context.view_layer.update()
    # The source's changes are applied in the rig's own space, so the animation plays wherever the
    # rig's object is and however it is turned or scaled (issue #17); the goals then go to world space.
    source_rest = {s: source.matrix_world @ source.data.bones[s].matrix_local for s, _ in mapping}
    target_rest = {t: rig.data.bones[t].matrix_local for _, t in mapping}
    world, world_rotation = rig.matrix_world.copy(), rig.matrix_world.to_quaternion()
    hips = next((s for s, t in mapping if t == "torso"), None)
    joint = joint if joint is not None or hips is None else target_rest["torso"].translation
    ratio = joint.z / source_rest[hips].translation.z if hips else 1.0
    controls = [t for _, t in mapping]
    anchors = {t: _control_above(rig.pose.bones[t], set(controls)) for t in controls}
    levels = defaultdict(list)
    for t in controls:
        levels[_depth(rig.data.bones[t])].append(t)

    rig.animation_data_create()
    action = bpy.data.actions.new(name)
    rig.animation_data.action = action
    frame = scene.frame_current
    slow, late = 0, {}  # late: control -> the pass it is posed in (`_pose_at_once`)
    try:
        for f in range(start, end + 1):
            scene.frame_set(f)
            goals = {}
            for s, t in mapping:
                pose = source.matrix_world @ source.pose.bones[s].matrix
                rotation = pose.to_quaternion() @ source_rest[s].to_quaternion().inverted() @ target_rest[t].to_quaternion()
                location = None
                if t == "torso":  # the hips joint moves as the source's hips do; the torso turns about it
                    moved = (pose.translation - source_rest[s].translation) * ratio
                    turn = pose.to_quaternion() @ source_rest[s].to_quaternion().inverted()
                    location = world @ (joint + moved + turn @ (target_rest[t].translation - joint))
                goals[t] = (world_rotation @ rotation, location)
            while True:
                _pose_at_once(rig, controls, anchors, goals, late)
                missed = _missed(rig, goals)
                if not missed:
                    break
                # The first to miss in each chain: its parent doesn't simply follow the control above it.
                found = {t for t in missed if anchors[t] not in missed} - set(late)
                if not found:
                    slow += 1
                    _pose_by_level(rig, levels, goals)
                    break
                late.update(dict.fromkeys(found, max(late.values(), default=0) + 1))
            for t in controls:
                pb = rig.pose.bones[t]
                rotation = "rotation_quaternion" if pb.rotation_mode == "QUATERNION" else "rotation_euler"
                pb.keyframe_insert(rotation, frame=f)
                if t == "torso":
                    pb.keyframe_insert("location", frame=f)
            if stretch_arms:
                for side in ("Left", "Right"):
                    arm = rig.pose.bones.get(f"{side} arm_fk")
                    if arm is not None:
                        arm.scale[1] = ARM_STRETCH
                        arm.keyframe_insert("scale", index=1, frame=f)
    finally:
        scene.frame_set(frame)
    return action, slow


def _pose_at_once(rig, controls, anchors, goals, late):
    """Gives every control (parents first) its goal: the world rotation and, for the torso, location.

    A control's basis depends on where its parent ends up this frame, which the scene only knows after
    an update. One update per bone depth was nearly all of the retarget's time, so the
    parent's pose is worked out instead: the bones between a control and the nearest control above it
    are taken to keep the place they have relative to that control, whose pose this frame is already
    decided. A constraint can break that (a finger's first bone follows the hand's deform bone, not
    the wrist control above it), which `_missed` finds; such a control is `late`: it and the controls
    below it are posed in a later pass, after an update, with its parent read from the scene. So a
    frame takes one update, plus one for each pass `late` names (one, on the rigs seen so far)."""
    world, inverse = rig.matrix_world, rig.matrix_world.inverted()
    decided = {}  # control -> its pose matrix this frame, in the rig's space
    passes = {}
    for t in controls:
        passes[t] = late[t] if t in late else passes.get(anchors[t], 0)
    for number in sorted(set(passes.values())):
        for t in (t for t in controls if passes[t] == number):
            pb = rig.pose.bones[t]
            parent = {}
            if pb.parent is not None:
                above = anchors[t]
                matrix = pb.parent.matrix
                if above is not None and t not in late:
                    matrix = decided[above] @ rig.pose.bones[above].matrix.inverted() @ matrix
                parent = {"parent_matrix": matrix, "parent_matrix_local": pb.parent.bone.matrix_local}
            current = world @ pb.bone.convert_local_to_pose(pb.matrix_basis, pb.bone.matrix_local, **parent)
            rotation, location = goals[t]
            decided[t] = inverse @ Matrix.LocRotScale(current.translation if location is None else location, rotation,
                                                      current.to_scale())
            _set_basis(pb, pb.bone.convert_local_to_pose(decided[t], pb.bone.matrix_local, **parent, invert=True),
                       location is not None)
        bpy.context.view_layer.update()


def _set_basis(pb, basis, with_location):
    """Sets the channels the retarget keys, the rotation and for the torso the location, and leaves the
    others as they are."""
    location, rotation, _ = basis.decompose()
    if pb.rotation_mode == "QUATERNION":
        pb.rotation_quaternion = rotation
    elif pb.rotation_mode == "AXIS_ANGLE":
        axis, angle = rotation.to_axis_angle()
        pb.rotation_axis_angle = (angle, *axis)
    else:
        pb.rotation_euler = rotation.to_euler(pb.rotation_mode)
    if with_location:
        pb.location = location


def _missed(rig, goals) -> set:
    """The controls the evaluated rig doesn't have at their goal."""
    missed = set()
    for t, (rotation, location) in goals.items():
        matrix = rig.matrix_world @ rig.pose.bones[t].matrix
        angle = matrix.to_quaternion().rotation_difference(rotation).angle
        if min(angle, 2 * math.pi - angle) > ROTATION_TOLERANCE \
                or (location is not None and (matrix.translation - location).length > LOCATION_TOLERANCE):
            missed.add(t)
    return missed


def _pose_by_level(rig, levels, goals):
    """As `_pose_at_once`, reading each control's parent from the scene: one update per bone depth."""
    inverse = rig.matrix_world.inverted()
    for _, level in sorted(levels.items()):
        for t in level:
            pb = rig.pose.bones[t]
            current = rig.matrix_world @ pb.matrix
            rotation, location = goals[t]
            pb.matrix = inverse @ Matrix.LocRotScale(current.translation if location is None else location, rotation, current.to_scale())
        bpy.context.view_layer.update()


def _control_above(pose_bone, controls):
    """The nearest of `controls` among the bone's ancestors, or None."""
    bone = pose_bone.parent
    while bone is not None and bone.name not in controls:
        bone = bone.parent
    return bone.name if bone is not None else None


def _depth(bone):
    depth = 0
    while bone.parent is not None:
        bone, depth = bone.parent, depth + 1
    return depth


def _name(path):
    """The action's name: the file's, without the exporter's "-p_cf_body_bone-N" ending."""
    stem = Path(path).stem
    return stem.split("-p_cf_body_bone")[0]
