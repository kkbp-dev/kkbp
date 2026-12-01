"""The Rigify Hook on a Character whose lowest visible vertex is under its feet, as with high heels
(issue 7): grounding (ADR 0027) lifts the rig, and the face rig, built after it, still sits on the
face. Heels are faked by making grounding find the floor HEEL lower than it is."""

import pytest
from mathutils import Vector

from bundle_copy import copy_bundle
from conftest import golden, kkbp, submodule

names = submodule("builtin.rigify.names")
ground = submodule("builtin.rigify.finish.ground")
eyes = submodule("builtin.rigify.finish.face.eyes")
character = submodule("character")
settings = submodule("settings")

HEEL = 0.08  # metres: issue 7's strappy heels reached 8.1 cm under the bare foot


@pytest.fixture(autouse=True)
def empty_scene():
    """Each test opens its imports from the scene cache."""
    yield


def _heels_import(scenes):
    def make(folder):
        copy = copy_bundle(golden("kk"), folder / "kk")
        lowest = ground.lowest_point
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(settings, "option_defaults", lambda: {})
            mp.setattr(ground, "lowest_point", lambda rig: lowest(rig) - HEEL)
            result = kkbp.api.import_bundle(copy, hooks=["Rigify"])
        assert result.ok, f"{result.failed_step}: {result.error}"
        return result.character_key

    return character.Character(scenes.get(("heels", "kk"), make))


def _face_bones(ch):
    shown = [b for name in (names.EYES_LAYER, names.EMOTIONS_LAYER) for b in ch.rig.data.collections_all[name].bones]
    return {b.name: ch.rig.matrix_world @ b.head_local for b in shown}


def test_heels_lift_the_character(scenes):
    ch = _heels_import(scenes)
    assert ground.lowest_point(ch.rig) == pytest.approx(HEEL, abs=1e-5)


def test_the_eye_target_is_level_with_the_eyes_on_heels(scenes):
    ch = _heels_import(scenes)
    measured = eyes.measure(ch.body)  # matrix_world is current in a freshly opened file
    z = (measured["L"].centre.z + measured["R"].centre.z) / 2
    target = ch.rig.matrix_world @ ch.rig.data.bones[names.EYE_TARGET_BONE].head_local
    assert target.z == pytest.approx(z, abs=1e-4)


def test_the_face_rig_moves_up_with_the_heels_and_nothing_else(scenes, golden_import):
    flat = _face_bones(golden_import("kk", hooks=["Rigify"])[1])
    heels = _face_bones(_heels_import(scenes))
    assert set(heels) == set(flat)
    lift = Vector((0.0, 0.0, HEEL))
    off = {name: round((heels[name] - lift - flat[name]).length * 1000, 2) for name in flat
           if (heels[name] - lift - flat[name]).length > 1e-4}
    assert not off, f"face controls off their place by mm: {off}"
