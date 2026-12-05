"""Import Animation: a walk FBX onto a copy of the KK Golden Sample's Rigify rig (D34).

The walk is made here, not committed (ADR 0031): shaped like the game's FBX animations, an armature
object "Armature" whose root bone is `p_cf_body_bone` and whose other bones carry the game's names, at
the rest positions of the bones the Rigify Hook renamed, with a 24-frame swing on the hips, spine, arms
and legs, written with Blender's FBX exporter at 1/FBX_SCALE, the scale the game's own come in.
"""

import math

import bpy
import pytest
from mathutils import Matrix, Quaternion, Vector

from conftest import submodule

ROOT = "p_cf_body_bone"  # the root bone of every FBX animation the game's exporter writes
character = submodule("character")
animation = submodule("tools.animation")
api = submodule("api")
bone_names = submodule("bone_names")
compat = submodule("compat")
editing = submodule("editing")
settings = submodule("settings")
FRAMES = 24
# The bones the walk moves, and how far each swings (radians about its rest X axis) over FRAMES.
SWING = {"hips": 0.05, "chest": 0.1, "left_upper_arm": 0.6, "right_upper_arm": -0.6, "left_lower_arm": 0.3,
         "right_lower_arm": 0.3, "left_upper_leg": -0.5, "right_upper_leg": 0.5, "left_lower_leg": 0.4,
         "right_lower_leg": 0.4}


@pytest.fixture(autouse=True)
def no_preferences(monkeypatch):
    monkeypatch.setattr(settings, "option_defaults", lambda: {})


@pytest.fixture
def walked(scenes, golden_import):
    """(Character, walk FBX, action): the KK Golden Sample with Rigify and the walk retargeted onto
    its rig. The retarget takes about ten seconds, so it is made once and each test opens a copy
    (SceneCache)."""
    def make(folder):
        result, rigged = golden_import("kk", hooks=["Rigify"])
        assert result.hooks[0].status == "ran", result.hooks
        path = _write_walk(rigged, folder)
        action = animation.import_animation(rigged, path, log=lambda m: None)
        return result.character_key, path, action.name

    key, path, name = scenes.get(("kk walk",), make)
    return character.Character(key), path, bpy.data.actions[name]


def _write_walk(rigged, folder, frames=FRAMES):
    """Writes the walk FBX for `rigged`'s skeleton into `folder` and returns its path; the armature
    it was made from is gone again. Each cycle of the walk takes FRAMES; `frames` is how many are
    written."""
    skeleton = rigged.bundle().skeleton
    metarig = rigged.armature.data.bones
    by_id = {b.id: b for b in skeleton.bones}
    # Bundle Id -> role, for every role the retargeting maps and the Rigify Hook renamed.
    roles = {b.id: b.role for b in skeleton.bones
             if b.role in animation.ROLE_TARGETS and bone_names.ROLE_NAMES.get(b.role, "") in metarig}

    def parent(bone_id):
        bone = by_id[bone_id].parent
        while bone is not None and bone not in roles:
            bone = by_id[bone].parent
        return bone

    data = bpy.data.armatures.new("Armature")
    source = bpy.data.objects.new("Armature", data)
    bpy.context.scene.collection.objects.link(source)
    source.matrix_world = rigged.armature.matrix_world
    with editing.editing(source):
        root = data.edit_bones.new(ROOT)
        root.head, root.tail = (0.0, 0.0, 0.0), (0.0, 0.0, 0.1)
        for bone_id, role in roles.items():
            rest = metarig[bone_names.ROLE_NAMES[role]]
            eb = data.edit_bones.new(bone_id)
            eb.head, eb.tail, eb.roll = rest.head_local, rest.tail_local, 0.0
            eb.matrix = rest.matrix_local
        for bone_id in roles:
            data.edit_bones[bone_id].parent = data.edit_bones[parent(bone_id) or ROOT]

    source.animation_data_create()
    source.animation_data.action = bpy.data.actions.new("walk")
    swinging = {b: SWING[r] for b, r in roles.items() if r in SWING}
    for frame in range(frames):  # from time 0, as the game's clips, which import from frame 1
        phase = math.sin(2 * math.pi * frame / FRAMES)
        for bone_id, amount in swinging.items():
            pb = source.pose.bones[bone_id]
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = (amount * phase, 0.0, 0.0)
            pb.keyframe_insert("rotation_euler", frame=frame)
        hips = source.pose.bones[next(b for b, r in roles.items() if r == "hips")]
        hips.location = (0.0, 0.02 * phase, 0.0)
        hips.keyframe_insert("location", frame=frame)

    path = folder / "walk.fbx"
    for obj in bpy.context.view_layer.objects:
        obj.select_set(obj == source)
    bpy.context.view_layer.objects.active = source
    scene = bpy.context.scene
    range_was = scene.frame_start, scene.frame_end
    scene.frame_start, scene.frame_end = 0, frames - 1  # the exporter bakes the scene's frames
    result = bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True, object_types={"ARMATURE"},
                                      global_scale=1 / animation.FBX_SCALE, add_leaf_bones=False, bake_anim=True,
                                      bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
                                      bake_anim_force_startend_keying=True)
    scene.frame_start, scene.frame_end = range_was
    assert result == {"FINISHED"}
    action = source.animation_data.action
    bpy.data.objects.remove(source)
    bpy.data.armatures.remove(data)
    bpy.data.actions.remove(action)
    return path


def _turn(matrix, rest):
    """The world rotation from rest to pose."""
    return matrix.to_quaternion() @ rest.to_quaternion().inverted()


def test_the_walk_drives_the_rig_like_the_game_bones(walked):
    rigged, walk, action = walked
    rig = rigged.rig
    assert action.name == "walk" and rig.animation_data.action == action
    assert not [o for o in bpy.data.objects if o.type == "ARMATURE" and o not in (rig, rigged.armature)
                and o.name.startswith("Armature") and "kkbp_key" not in o]  # the FBX's armature went
    source = next(o for o in compat.import_fbx(walk, animation.FBX_SCALE) if o.type == "ARMATURE")
    for frame in (6, 15):
        bpy.context.scene.frame_set(frame)
        for game, deform in (("cf_j_arm00_L", "DEF-Left arm"), ("cf_j_thigh00_R", "DEF-Right leg"),
                             ("cf_j_spine02", "DEF-Chest")):
            want = _turn(source.matrix_world @ source.pose.bones[game].matrix,
                         source.matrix_world @ source.data.bones[game].matrix_local)
            got = _turn(rig.matrix_world @ rig.pose.bones[deform].matrix,
                        rig.matrix_world @ rig.data.bones[deform].matrix_local)
            # Where each turn points the deform bone: Rigify spreads twist along its limb chains, so
            # the bone's direction is compared, not its roll.
            axis = (rig.matrix_world @ rig.data.bones[deform].matrix_local).to_3x3() @ Vector((0.0, 1.0, 0.0))
            angle = math.degrees((want @ axis).angle(got @ axis))
            assert angle < 5, (frame, game, angle)


def test_a_moved_and_rotated_rig_gets_the_same_animation(walked):
    """Issue #17: the animation plays in the rig's own space, wherever its object is and however it
    is turned. The walk onto the rig as imported, then onto the same rig turned 90 degrees about Z,
    tipped 30 degrees about X and moved, gives every control the same pose in the rig's space."""
    rigged, walk, _ = walked
    rig = rigged.rig
    controls = [t for _, t in animation.pairs(rigged.bundle().skeleton, _fbx_source(walk), rig)]
    _remove_imported_source()
    frames = (6, 15)
    before = {}
    for frame in frames:
        bpy.context.scene.frame_set(frame)
        before[frame] = {t: rig.pose.bones[t].matrix.copy() for t in controls}
    rig.animation_data.action = None
    rig.matrix_world = Matrix.Translation((1.0, -2.0, 0.5)) @ Matrix.Rotation(math.radians(90), 4, "Z") @ \
        Matrix.Rotation(math.radians(30), 4, "X")
    bpy.context.view_layer.update()
    animation.import_animation(rigged, walk, log=lambda m: None)
    for frame in frames:
        bpy.context.scene.frame_set(frame)
        for t in controls:
            got, want = rig.pose.bones[t].matrix, before[frame][t]
            angle = got.to_quaternion().rotation_difference(want.to_quaternion()).angle
            angle = math.degrees(min(angle, 2 * math.pi - angle))  # q and -q are the same turn
            assert angle < 0.1, (frame, t, angle)
            assert (got.translation - want.translation).length < 1e-4, (frame, t, got.translation, want.translation)


def _fbx_source(path):
    return next(o for o in compat.import_fbx(path, animation.FBX_SCALE) if o.type == "ARMATURE")


def _remove_imported_source():
    for obj in [o for o in bpy.data.objects if o.type == "ARMATURE" and "kkbp_key" not in o]:
        bpy.data.objects.remove(obj)


def test_the_meshes_are_back_after_the_retarget(walked):
    """The meshes are kept out of the evaluation only while the retarget runs."""
    rigged, _, _ = walked
    meshes = [o for o in rigged.parts() if o.type == "MESH"]
    assert meshes and not any(o.hide_viewport for o in meshes)


def test_a_frame_the_quick_way_misses_is_posed_level_by_level(golden_import, tmp_path, monkeypatch):
    """When the controls don't reach their goals with one or two updates, the frame is posed
    with an update for each bone depth, and the result is the same."""
    result, rigged = golden_import("kk", hooks=["Rigify"])
    path = _write_walk(rigged, tmp_path)
    real, frames = animation._missed, set()

    def misses_at_first(rig, goals):
        frame = bpy.context.scene.frame_current
        if frame <= 6:  # these frames always "miss", so they take the slow way
            frames.add(frame)
            return set(goals)
        return real(rig, goals)

    monkeypatch.setattr(animation, "_missed", misses_at_first)
    said = []
    animation.import_animation(rigged, path, log=said.append)
    assert any(f"{len(frames)} frames were posed the slower way" in line for line in said), (said, sorted(frames))
    rig = rigged.rig
    source = next(o for o in compat.import_fbx(path, animation.FBX_SCALE) if o.type == "ARMATURE")
    bpy.context.scene.frame_set(6)
    for game, deform in (("cf_j_arm00_L", "DEF-Left arm"), ("cf_j_thigh00_R", "DEF-Right leg")):
        want = _turn(source.matrix_world @ source.pose.bones[game].matrix,
                     source.matrix_world @ source.data.bones[game].matrix_local)
        got = _turn(rig.matrix_world @ rig.pose.bones[deform].matrix,
                    rig.matrix_world @ rig.data.bones[deform].matrix_local)
        axis = (rig.matrix_world @ rig.data.bones[deform].matrix_local).to_3x3() @ Vector((0.0, 1.0, 0.0))
        assert math.degrees((want @ axis).angle(got @ axis)) < 5, game


def _hips_source(rigged, joint, turn, move):
    """A source armature with only the game's hips bone, at `joint` in the rig's space; at frame 2 the
    hips turn by `turn` about their head and move by `move`."""
    hips = rigged.bundle().skeleton.by_role("hips")
    data = bpy.data.armatures.new("Hips source")
    source = bpy.data.objects.new("Hips source", data)
    bpy.context.scene.collection.objects.link(source)
    source.matrix_world = rigged.rig.matrix_world
    with editing.editing(source):
        eb = data.edit_bones.new(hips.id)
        eb.head, eb.tail = joint, joint + Vector((0.0, 0.0, 0.1))
    source.animation_data_create()
    source.animation_data.action = bpy.data.actions.new("lie down")
    pb = source.pose.bones[hips.id]
    pb.rotation_mode = "QUATERNION"
    about_joint = Matrix.Translation(joint + move) @ turn.to_matrix().to_4x4() @ Matrix.Translation(-joint)
    for frame, basis in ((1, Matrix()), (2, about_joint)):
        pb.matrix = basis @ pb.bone.matrix_local
        pb.keyframe_insert("rotation_quaternion", frame=frame)
        pb.keyframe_insert("location", frame=frame)
    return source


def test_the_hips_joint_follows_the_source_hips(golden_import):
    """ADR 0065: a source that lays its hips down and moves them moves the game's hips joint the same
    way. The torso control sits below the joint, and turning the body about the control shifted a
    lying Character by several centimetres."""
    result, rigged = golden_import("kk", hooks=["Rigify"])
    rig, skeleton = rigged.rig, rigged.bundle().skeleton
    game = animation.game_heads(skeleton)
    hips, spine = skeleton.by_role("hips"), skeleton.by_role("spine")
    # The joint, found here from the spine bone, which the Rigify Hook moves only to the floor with the rest
    joint = game[hips.id] + (rig.data.bones[rigged.bone(spine.id)].head_local - game[spine.id])
    assert (animation.hips_joint(rigged) - joint).length < 1e-4
    assert api.hips_joint is animation.hips_joint  # public since hook interface 2.5
    turn, move = Quaternion((1.0, 0.0, 0.0), math.radians(90)), Vector((0.0, 0.2, -0.6))
    source = _hips_source(rigged, joint, turn, move)
    assert [t for _, t in animation.pairs(skeleton, source, rig)] == ["torso"]
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 10, 20
    action = api.retarget(rigged, source)  # the public retarget, from a source no FBX made
    bpy.data.objects.remove(source)
    assert action.name.startswith("lie down") and rig.animation_data.action == action
    assert tuple(action.frame_range) == (1, 2) and (scene.frame_start, scene.frame_end) == (10, 20)
    bpy.context.scene.frame_set(2)
    torso = rig.pose.bones["torso"]
    moved = torso.matrix @ torso.bone.matrix_local.inverted() @ joint
    assert (moved - (joint + move)).length < 1e-3, (moved, joint + move)
    angle = torso.matrix.to_quaternion().rotation_difference(turn @ torso.bone.matrix_local.to_quaternion()).angle
    assert math.degrees(min(angle, 2 * math.pi - angle)) < 0.1


def test_retarget_needs_armatures_the_scene_evaluates(golden_import):
    """A rig or source that isn't evaluated keeps the pose it had, and the retarget would read stale
    bones: kkbp.retarget refuses them. Hidden with the eye icon, an armature is still evaluated."""
    result, rigged = golden_import("kk", hooks=["Rigify"])
    rig = rigged.rig
    source = _hips_source(rigged, animation.hips_joint(rigged), Quaternion(), Vector((0.0, 0.0, -0.1)))
    for obj in (rig, source):
        obj.hide_viewport = True
        with pytest.raises(ValueError, match="isn't evaluated"):
            api.retarget(rigged, source)
        obj.hide_viewport = False
    hidden = bpy.data.collections.new("Disabled")
    bpy.context.scene.collection.children.link(hidden)
    hidden.objects.link(source)
    bpy.context.scene.collection.objects.unlink(source)
    hidden.hide_viewport = True
    with pytest.raises(ValueError, match="isn't evaluated"):
        api.retarget(rigged, source)
    hidden.hide_viewport = False
    rig.hide_set(True)
    assert api.retarget(rigged, source).name.startswith("lie down")
    with pytest.raises(ValueError, match="not an armature"):
        api.retarget(rigged, rigged.body)


def test_ik_snap_switches_the_limbs_to_ik(walked):
    rigged, _, _ = walked
    bpy.context.scene.frame_set(10)
    animation.ik_snap(rigged.rig)
    assert all(rigged.rig.pose.bones[f"{limb}_parent"]["IK_FK"] == 0 for limb in animation.LIMBS)


def test_the_fbx_importer_gets_every_option_it_has():
    """As the Mesh Loader's glTF options: a Blender update that adds an option fails here, so that it
    gets a deliberate value in compat.FBX_OPTIONS."""
    properties = [p.identifier for p in bpy.ops.wm.fbx_import.get_rna_type().properties]
    assert [o for o in compat.FBX_OPTIONS if o not in properties] == []
    assert [p for p in properties if p not in compat.FBX_OPTIONS and p not in compat.FBX_UI_PROPERTIES
            and not p.startswith("filter_")] == []


def _armatures():
    return {o.name for o in bpy.data.objects if o.type == "ARMATURE"}


def test_import_animation_works_under_a_context_override_from_pose_mode(golden_import, tmp_path):
    """ADR 0053: a script ran Import Animation under `temp_override(active_object=rig)` with the rig in
    Pose Mode, and Blender's Python FBX importer, whose mode changes follow the context's active
    object, left the FBX's armature in Edit Mode with no pose bones and raised."""
    result, rigged = golden_import("kk", hooks=["Rigify"])
    path = _write_walk(rigged, tmp_path, frames=3)
    rig, before, actions = rigged.rig, _armatures(), set(bpy.data.actions)
    editing.switch(rig, "POSE")
    with bpy.context.temp_override(object=rig, active_object=rig):
        assert bpy.ops.kkbp.import_animation(filepath=str(path)) == {"FINISHED"}
    action = rig.animation_data.action
    assert action.name == "walk" and tuple(action.frame_range) == (1, 3)
    assert _armatures() == before and set(bpy.data.actions) == actions | {action}  # the FBX's are gone
    assert all(o.mode in ("OBJECT", "POSE") for o in bpy.data.objects)


def test_a_failed_import_leaves_nothing_behind(golden_import, tmp_path, monkeypatch):
    """An FBX import that fails part way, with its armature in Edit Mode (as the Python importer
    did), leaves no armature behind and Blender in Object Mode, so Import Animation can run again."""
    result, rigged = golden_import("kk", hooks=["Rigify"])
    path = _write_walk(rigged, tmp_path, frames=3)
    rig, before, actions = rigged.rig, _armatures(), set(bpy.data.actions)

    def fails_half_way(filepath, scale):
        arm = bpy.data.objects.new("Armature", bpy.data.armatures.new("Armature"))
        bpy.context.view_layer.active_layer_collection.collection.objects.link(arm)
        arm.animation_data_create().action = bpy.data.actions.new("Armature|clip|Base Layer")
        editing.switch(arm, "EDIT")
        arm.data.edit_bones.new(ROOT)
        raise RuntimeError("Error: Python: KeyError: 'bpy_prop_collection[key]: key \"p_cf_body_bone\" not found'")

    monkeypatch.setattr(compat, "_run_fbx_importer", fails_half_way)
    editing.switch(rig, "POSE")
    # bpy.ops raises the operator's error report.
    with bpy.context.temp_override(object=rig, active_object=rig), pytest.raises(RuntimeError, match="p_cf_body_bone"):
        bpy.ops.kkbp.import_animation(filepath=str(path))
    assert _armatures() == before and set(bpy.data.actions) == actions
    assert bpy.context.mode == "OBJECT" and all(o.mode in ("OBJECT", "POSE") for o in bpy.data.objects)
    monkeypatch.undo()
    with bpy.context.temp_override(object=rig, active_object=rig):
        assert bpy.ops.kkbp.import_animation.poll()
