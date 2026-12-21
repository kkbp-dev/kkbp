"""The order of the material slots: Eevee draws one object's Blended materials in slot order, so the
lower eyeline goes before the upper ones, the eyes and eye whites before the eyelines and SVS's
eyelash (ADR 0069) and the eye whites before the eyes; and the face goes first, as the Outlines Hook gives slot 0 the face's
outline."""

from types import SimpleNamespace

import bpy
import pytest

from conftest import submodule

mesh_steps = submodule("steps.mesh")
character = submodule("character")
STEPS = submodule("pipeline.steps").STEPS
SLOT_STEPS = (mesh_steps.order_material_slots, mesh_steps.draw_eye_whites_before_eyes)

ROLES = {"face": "face", "iris_l": "eye_l", "iris_r": "eye_r", "white_l": "eye_white", "white_r": "eye_white",
         "lower": "eyeline_lower", "upper": "eyeline_upper", "shadow": "eyeline_shadow", "lash": "eyelash"}


def _ordered(order):
    order = list(order)
    mesh_steps._move_before(order, ROLES, ("eyeline_lower",), ("eyeline_upper",))
    mesh_steps._move_before(order, ROLES, mesh_steps.EYES, mesh_steps.EYELINES, only_if_after=True)
    mesh_steps._move_before(order, ROLES, ("eye_white",), ("eye_l", "eye_r"), only_if_after=True)
    order.sort(key=lambda m: ROLES[m] != "face")
    return order


def test_a_head_mod_that_lists_the_eyes_first_gets_its_eye_whites_before_them():
    """Seen on 80 headmods, whose eye whites, a little in front of the eyes, hid them."""
    assert _ordered(["face", "iris_l", "iris_r", "white_l", "white_r"]) == \
        ["face", "white_l", "white_r", "iris_l", "iris_r"]


def test_eye_whites_already_before_the_eyes_stay_where_they_are():
    assert _ordered(["face", "white_l", "white_r", "iris_l", "iris_r"]) == \
        ["face", "white_l", "white_r", "iris_l", "iris_r"]


def test_a_face_listed_after_the_eyes_goes_first():
    """107 headmods; the Outlines Hook warned that Body's outline may use the wrong material."""
    assert _ordered(["white_l", "iris_l", "lower", "upper", "face"]) == ["face", "white_l", "iris_l", "lower", "upper"]


def test_the_lower_eyeline_still_goes_just_before_the_upper():
    assert _ordered(["lower", "face", "upper"]) == ["face", "lower", "upper"]


def test_the_eyes_and_eye_whites_go_before_the_eyelines():
    """KK's and KKS's bundle order. The games' render queues draw the eye whites, then the eyes, then the
    eyelines; drawn after them, the eye white showed past the closed eye's upper eyeline."""
    assert _ordered(["face", "lower", "upper", "shadow", "white_l", "white_r", "iris_l", "iris_r"]) == \
        ["face", "white_l", "white_r", "iris_l", "iris_r", "lower", "upper", "shadow"]


def test_the_eyeline_shadow_stays_after_the_upper_eyeline():
    """As KKS draws it, and KK with the eyes in front of the hair."""
    assert _ordered(["face", "upper", "shadow", "lower", "iris_l", "white_l"]) == \
        ["face", "white_l", "iris_l", "lower", "upper", "shadow"]


def test_eyes_already_before_the_eyelines_stay_where_they_are():
    assert _ordered(["face", "white_l", "iris_l", "lower", "upper", "shadow"]) == \
        ["face", "white_l", "iris_l", "lower", "upper", "shadow"]


def _slots_after_the_step(game, order):
    """Runs the slot Steps the Core Import runs for `game`, as its Step list says, on one mesh whose
    slots, and the bundle, list the materials in `order`."""
    mesh = bpy.data.meshes.new("slots")
    for m in order:
        material = bpy.data.materials.new(m)
        material["id"] = m
        mesh.materials.append(material)
    obj = bpy.data.objects.new("slots", mesh)
    bundle = SimpleNamespace(passes=[SimpleNamespace(meshes=[SimpleNamespace(materials=list(order))])],
                             material=lambda m: SimpleNamespace(role=ROLES[m]))
    ctx = SimpleNamespace(bundle=bundle, character=SimpleNamespace(parts=lambda *a, **k: [obj]))
    for step in [s for s in STEPS if s.fn in SLOT_STEPS]:
        if step.runs_on(game):
            step.fn(ctx)
    return [s.material["id"] for s in obj.material_slots]


def test_only_kk_and_kks_move_the_eye_whites():
    step = next(s for s in STEPS if s.fn is mesh_steps.draw_eye_whites_before_eyes)
    assert step.games == ("KK", "KKS")


def test_the_step_puts_a_kk_head_mods_eye_whites_before_its_eyes_and_its_face_first():
    """016c4f27's order; KK's eye whites are Blended though the bundle calls them cutout."""
    assert _slots_after_the_step("KK", ["iris_l", "iris_r", "white_l", "white_r", "face"]) == \
        ["face", "white_l", "white_r", "iris_l", "iris_r"]


def test_the_steps_draw_kkss_eyelines_over_its_eyes():
    """KKS's bundle lists the upper eyeline, its shadow, the lower eyeline, then the eyes."""
    assert _slots_after_the_step("KKS", ["face", "upper", "shadow", "lower", "white_l", "white_r", "iris_l",
                                         "iris_r"]) == \
        ["face", "white_l", "white_r", "iris_l", "iris_r", "lower", "upper", "shadow"]


def test_the_step_keeps_svs_eye_whites_where_they_are():
    """SVS draws its eye whites Dithered, under the Blended eyes whatever their slot."""
    assert _slots_after_the_step("SVS", ["iris_l", "iris_r", "white_l", "white_r", "face"]) == \
        ["face", "iris_l", "iris_r", "white_l", "white_r"]


def test_the_steps_draw_svss_eyelash_over_its_eyes():
    """The SVS Sample Card's Body lists the left eye, the eyelash, then the right eye, which drew over the
    eyelash with the lid closed (issue 67). SVS draws the eyes at render queue 2801, the eyelash at 2803."""
    assert _slots_after_the_step("SVS", ["face", "iris_l", "lash", "iris_r", "white_l", "white_r"]) == \
        ["face", "iris_l", "iris_r", "white_l", "white_r", "lash"]


@pytest.mark.parametrize("sample", ["kk", "kks", "svs"])
def test_body_draws_its_blended_eye_whites_before_its_eyes(golden_import, sample):
    """SVS's eye whites are opaque, which Eevee draws first whatever their slot."""
    _, ch = golden_import(sample)
    roles = [slot.material.get(character.ROLE) if slot.material.surface_render_method == "BLENDED" else None
             for slot in ch.body.material_slots if slot.material]
    eyes = [i for i, r in enumerate(roles) if r in ("eye_l", "eye_r")]
    whites = [i for i, r in enumerate(roles) if r == "eye_white"]
    if not eyes or not whites:
        pytest.skip(f"{sample}'s Body has no Blended eye whites")
    assert max(whites) < min(eyes)


@pytest.mark.parametrize("sample", ["kk", "kks", "svs"])
def test_body_draws_its_blended_eyelines_after_its_eyes_and_eye_whites(golden_import, sample):
    """SVS's eyelash counts as an eyeline; its eyelid is Dithered, which Eevee draws first."""
    _, ch = golden_import(sample)
    roles = [slot.material.get(character.ROLE) if slot.material.surface_render_method == "BLENDED" else None
             for slot in ch.body.material_slots if slot.material]
    eyes = [i for i, r in enumerate(roles) if r in mesh_steps.EYES]
    eyelines = [i for i, r in enumerate(roles) if r in mesh_steps.EYELINES]
    if not eyes or not eyelines:
        pytest.skip(f"{sample}'s Body has no Blended eyelines")
    assert max(eyes) < min(eyelines)


@pytest.mark.parametrize("sample", ["kk", "kks", "svs"])
def test_body_has_its_face_first(golden_import, sample):
    _, ch = golden_import(sample)
    assert ch.body.material_slots[0].material.get(character.ROLE) == "face"
