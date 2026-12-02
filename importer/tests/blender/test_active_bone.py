"""Hiding a bone collection moves the rig's active bone off it (issue #16), on a small hand-built rig.

The message bus only reports changes while Blender's UI runs, so these tests call keep_visible()
themselves, as the subscription does."""

import bpy

from conftest import submodule

active_bone = submodule("active_bone")
character = submodule("character")
editing = submodule("editing").editing


def _rig(role="rig"):
    """A rig with bones a, b (Torso), c, d (Emotions) and e (Torso), in that order."""
    obj = bpy.data.objects.new("Rig", bpy.data.armatures.new("Rig"))
    bpy.context.scene.collection.objects.link(obj)
    with editing(obj, "EDIT"):
        for i, name in enumerate("abcde"):
            bone = obj.data.edit_bones.new(name)
            bone.head, bone.tail = (i, 0.0, 0.0), (i, 0.0, 1.0)
    torso = obj.data.collections.new("Torso")
    emotions = obj.data.collections.new("Emotions")
    for name in "abe":
        torso.assign(obj.data.bones[name])
    for name in "cd":
        emotions.assign(obj.data.bones[name])
    if role is not None:
        obj[character.ROLE] = role
    return obj


def _activate(rig, name):
    for pb in rig.pose.bones:
        pb.select = pb.name == name
    rig.data.bones.active = rig.data.bones[name]


def _hide(rig, *layers):
    for layer in layers:
        rig.data.collections_all[layer].is_visible = False
    active_bone.keep_visible()


def test_hiding_the_active_bones_layer_makes_the_next_visible_bone_active():
    rig = _rig()
    _activate(rig, "c")
    _hide(rig, "Emotions")
    assert rig.data.bones.active.name == "e"  # d is hidden too; e comes next
    assert rig.pose.bones["e"].select and not rig.pose.bones["c"].select


def test_every_layer_does_it():
    rig = _rig()
    _activate(rig, "b")
    _hide(rig, "Torso")
    assert rig.data.bones.active.name == "c"


def test_the_search_wraps_round_the_rig():
    rig = _rig()
    rig.data.collections_all["Torso"].unassign(rig.data.bones["e"])
    rig.data.collections_all["Emotions"].assign(rig.data.bones["e"])
    _activate(rig, "d")
    _hide(rig, "Emotions")
    assert rig.data.bones.active.name == "a"


def test_an_active_bone_that_still_shows_stays():
    rig = _rig()
    _activate(rig, "a")
    _hide(rig, "Emotions")
    assert rig.data.bones.active.name == "a"


def test_other_armatures_and_a_rig_with_nothing_visible_are_left_alone():
    deform = _rig(role="armature")  # the Character's deform armature: not the rig
    _activate(deform, "c")
    _hide(deform, "Emotions")
    assert deform.data.bones.active.name == "c"
    rig = _rig()
    _activate(rig, "c")
    _hide(rig, "Torso", "Emotions")
    assert rig.data.bones.active.name == "c"


def test_it_listens_again_after_a_file_loads():
    """Loading a file clears the message bus; the load_post handler subscribes again."""
    assert active_bone._after_load in bpy.app.handlers.load_post
