"""The Body Without Clothes key (ADR 0072), on a copy of the KK golden sample given one
(bare_body.py): the Core Import keeps it, SFW removes it, and the Rigify Hook drives it from the
body board, in the NSFW collection, where a second slider shows the skin the alpha mask hides."""

import json

import bpy
import pytest

from bare_body import NAME, add_body_key
from bundle_copy import copy_bundle
from conftest import golden, kkbp, submodule

character = submodule("character")
settings = submodule("settings")
names = submodule("builtin.rigify.names")
board = submodule("builtin.rigify.finish.face.board")
body_board = submodule("builtin.rigify.finish.body_board")
outlines = submodule("builtin.outlines")
templates = submodule("templates")

SLIDER = names.BOARD_CONTROL_PREFIX + NAME
BOARD_BONES = (names.BODY_BOARD_BONE, names.BODY_BOARD_LABELS_BONE, SLIDER, names.BODY_SKIN_SLIDER)


@pytest.fixture
def bare_import(scenes):
    def _import(hooks=(), options=None):
        key = ("bare body", tuple(hooks), json.dumps(options or {}, sort_keys=True))

        def make(folder):
            copy = copy_bundle(golden("kk"), folder / "kk")
            add_body_key(copy)
            with pytest.MonkeyPatch.context() as mp:
                mp.setattr(settings, "option_defaults", lambda: {})
                result = kkbp.api.import_bundle(copy, hooks=list(hooks), options=dict(options or {}))
            assert result.ok, f"{result.failed_step}: {result.error}"
            return result

        result = scenes.get(key, make)
        return result, character.Character(result.character_key)
    return _import


def test_the_core_import_keeps_the_key_at_0(bare_import):
    _, ch = bare_import()
    key = ch.body.data.shape_keys.key_blocks[NAME]
    assert key.value == 0.0
    co = [0.0] * (3 * len(key.data))
    key.data.foreach_get("co", co)
    rest = [0.0] * len(co)
    key.relative_key.data.foreach_get("co", rest)
    assert max(abs(a - b) for a, b in zip(co, rest)) == pytest.approx(0.01, abs=1e-5)


def test_sfw_removes_the_key(bare_import):
    _, ch = bare_import(hooks=["SFW"], options={"sfw_mode": True})
    assert NAME not in ch.body.data.shape_keys.key_blocks


def test_the_body_board_drives_the_key_from_the_nsfw_collection(bare_import):
    _, ch = bare_import(hooks=["Rigify"])
    rig, key = ch.rig, ch.body.data.shape_keys.key_blocks[NAME]
    for name in BOARD_BONES:
        assert [c.name for c in rig.data.bones[name].collections] == [names.NSFW_LAYER], name
    assert rig.data.bones[names.BODY_BOARD_BONE].hide_select
    assert rig.data.bones[names.BODY_BOARD_LABELS_BONE].hide_select
    assert not rig.data.bones[SLIDER].hide_select
    assert not rig.data.collections_all[names.NSFW_LAYER].is_visible  # hidden until the user shows NSFW

    slider = rig.pose.bones[SLIDER]
    for x, value in ((0.0, 0.0), (board.SLIDE / 2, 0.5), (board.SLIDE, 1.0), (2 * board.SLIDE, 1.0)):
        slider.location.x = x
        bpy.context.view_layer.update()
        assert key.value == pytest.approx(value, abs=1e-4), x


def test_the_board_sits_beside_the_chest_and_follows_it(bare_import):
    _, ch = bare_import(hooks=["Rigify"])
    rig = ch.rig
    frame = rig.data.bones[names.BODY_BOARD_BONE]
    chest = rig.data.bones[names.ORIGINAL_BONE_PREFIX + names.UPPER_CHEST_BONE]
    assert frame.parent == chest
    side = max(v.co.x for v in ch.body.data.vertices if abs(v.co.z - chest.head_local.z) < 0.08)
    assert frame.head_local.x > side
    assert frame.head_local.z == pytest.approx(chest.head_local.z, abs=1e-5)


def test_sfw_and_rigify_make_no_board(bare_import):
    _, ch = bare_import(hooks=["SFW", "Rigify"], options={"sfw_mode": True})
    assert not any(name in ch.rig.data.bones for name in BOARD_BONES)


def _skin(body):
    skin = [s.material for s in body.material_slots
            if s.material is not None and s.material.get(character.ROLE) == body_board.SKIN_MATERIAL_ROLE]
    ids = {m.get(character.ID) for m in skin}
    lines = [s.material for s in body.material_slots
             if s.material is not None and s.material.get(outlines.OUTLINE) in ids]
    return list(dict.fromkeys(skin)), list(dict.fromkeys(lines))


def test_the_skin_slider_shows_the_skin_the_alpha_mask_hides_on_the_body_and_its_outline(bare_import):
    _, ch = bare_import(hooks=["Outlines", "Rigify"])
    rig, body = ch.rig, ch.body
    skin, lines = _skin(body)
    assert skin and lines
    slider = rig.pose.bones[names.BODY_SKIN_SLIDER]
    try:
        for x, value in ((0.0, 2), (0.45 * board.SLIDE, 2), (0.55 * board.SLIDE, 0), (board.SLIDE, 0)):
            slider.location.x = x
            bpy.context.view_layer.update()
            for mat in skin + lines:
                assert templates.value_on(body, mat, body_board.FORCE_VISIBILITY) == value, (mat.name, x)
                assert templates.param(mat, body_board.FORCE_VISIBILITY).default_value == 2  # the game's, kept
    finally:
        slider.location.x = 0.0
        bpy.context.view_layer.update()
    drivers = [d for d in body.animation_data.drivers if "force_visibility" in d.data_path]
    assert len(drivers) == len(skin + lines)
    assert all(d.driver.is_simple_expression for d in drivers)


def test_a_principled_body_gets_no_skin_slider(bare_import):
    """Principled ignores the alpha mask, so there is no hidden skin to show."""
    _, ch = bare_import(hooks=["Convert shaders", "Rigify"], options={"convert_shaders": "principled"})
    bones = ch.rig.data.bones
    assert names.BODY_SKIN_SLIDER not in bones
    assert SLIDER in bones
