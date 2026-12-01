"""The order of the material slots: Eevee draws one object's Blended materials in slot order, so the
lower eyeline goes before the upper ones and the eye whites before the eyes."""

import pytest

from conftest import submodule

mesh_steps = submodule("steps.mesh")
character = submodule("character")

ROLES = {"face": "face", "iris_l": "eye_l", "iris_r": "eye_r", "white_l": "eye_white", "white_r": "eye_white",
         "lower": "eyeline_lower", "upper": "eyeline_upper"}


def _ordered(order):
    order = list(order)
    mesh_steps._move_before(order, ROLES, ("eyeline_lower",), ("eyeline_upper",))
    mesh_steps._move_before(order, ROLES, ("eye_white",), ("eye_l", "eye_r"), only_if_after=True)
    return order


def test_a_head_mod_that_lists_the_eyes_first_gets_its_eye_whites_before_them():
    """Seen on 80 headmods, whose eye whites, a little in front of the eyes, hid them."""
    assert _ordered(["face", "iris_l", "iris_r", "white_l", "white_r"]) == ["face", "white_l", "white_r", "iris_l", "iris_r"]


def test_eye_whites_already_before_the_eyes_stay_where_they_are():
    assert _ordered(["white_l", "face", "white_r", "iris_l", "iris_r"]) == ["white_l", "face", "white_r", "iris_l", "iris_r"]


def test_the_lower_eyeline_still_goes_just_before_the_upper():
    assert _ordered(["lower", "face", "upper"]) == ["face", "lower", "upper"]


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
