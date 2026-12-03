"""The Sun Hook on a copy of the KK golden sample, after Rigify (issue #10)."""

import bpy
import pytest

from conftest import submodule

sun = submodule("builtin.sun")
steps = submodule("pipeline.steps")
character = submodule("character")

HOOKS = ["Rigify", "Sun"]
OPTIONS = {"armature": "rigify", "use_sun": True}


@pytest.fixture
def ch(golden_import):
    """The import, made once and opened afresh for each test."""
    result, ch = golden_import("kk", hooks=HOOKS, options=OPTIONS)
    assert [h.status for h in result.hooks] == ["ran"] * len(HOOKS), result.hooks
    return ch


def test_the_hook_is_off_by_default_and_runs_after_the_hooks_that_add_parts():
    assert sun.SWITCH.default is False
    order = steps.BUILTIN_HOOKS
    assert order.index("Sun") > max(order.index(h) for h in ("Face cards", "Rigify", "Separate Eyes", "Low poly"))
    assert order[-1] == "Delete default scene"


def test_the_character_gets_one_sun_of_strength_two_in_its_collection(ch):
    suns = ch.parts("sun")
    assert len(suns) == 1
    obj = suns[0]
    assert obj.type == "LIGHT" and obj.data.type == "SUN" and obj.data.energy == pytest.approx(2.0)
    assert list(obj.users_collection) == [ch.collection]


def test_the_sun_lights_only_the_characters_collection(ch):
    obj = ch.parts("sun")[0]
    assert obj.light_linking.receiver_collection == ch.collection
    assert obj.light_linking.blocker_collection is None  # shadows as usual


def test_two_characters_each_get_their_own_sun(golden_import):
    _, first = golden_import("kk", hooks=["Sun"], options={"use_sun": True})
    kkbp = submodule("api")
    second = character.Character(kkbp.import_bundle(first.bundle_path, hooks=["Sun"], options={"use_sun": True}).character_key)
    one, two = first.parts("sun"), second.parts("sun")
    assert len(one) == len(two) == 1 and one[0] != two[0]
    assert two[0].light_linking.receiver_collection == second.collection


def test_off_adds_no_sun(golden_import):
    _, ch = golden_import("kk", hooks=["Sun"], options={"use_sun": False})
    assert not ch.parts("sun")
    assert not [o for o in bpy.data.objects if o.type == "LIGHT"]


def test_running_the_hook_again_replaces_the_sun(ch):
    lights = len(bpy.data.lights)
    submodule("tools.run_hook").run_hook(ch, "Sun", {"use_sun": True})
    assert len(ch.parts("sun")) == 1
    assert len(bpy.data.lights) == lights


def test_the_sun_turns_with_the_rig(ch):
    obj = ch.parts("sun")[0]
    assert obj.parent == ch.rig
    before = obj.matrix_world.to_quaternion()
    ch.rig.rotation_euler.z += 1.0
    bpy.context.view_layer.update()
    assert abs(before.rotation_difference(obj.matrix_world.to_quaternion()).angle - 1.0) < 1e-4


def test_without_rigify_the_sun_follows_the_armature(golden_import):
    _, plain = golden_import("kk", hooks=["Sun"], options={"use_sun": True})
    assert plain.rig is None and plain.parts("sun")[0].parent == plain.armature
