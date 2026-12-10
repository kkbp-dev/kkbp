"""The rest face is the game's open eyes, "Eye Default", and "Eye Wide Open" opens them all the way
(the rest_on_eye_default Step, ADR 0068)."""

import numpy as np
import pytest

from bundle_builder import BundleBuilder
from conftest import kkbp, submodule

character = submodule("character")
settings = submodule("settings")
mesh = submodule("steps.mesh")


@pytest.fixture(autouse=True)
def no_preferences(monkeypatch):
    monkeypatch.setattr(settings, "option_defaults", lambda: {})


def _builder():
    """The builder's Character with "Eye Default": the face's 6th expression, so it moves the face
    6 mm (the builder moves it 1 mm more for each expression on it, along glTF +Z: Blender -Y)."""
    b = BundleBuilder()
    b.add_expression("cf_O_face", "Eye Default", "eye", game_name="デフォルト")
    return b


def _import(path):
    result = kkbp.api.import_bundle(path, hooks=[])
    assert result.ok, f"{result.failed_step}: {result.error}"
    return character.Character(result.character_key)


def _co(data):
    co = np.empty(len(data) * 3)
    data.foreach_get("co", co)
    return co.reshape(-1, 3)


def _rise(keys, name, face):
    """How far key `name` moves the `face` vertices from the Basis along the builder's offset (glTF
    +Z, Blender -Y); the same for each."""
    rise = -(_co(keys[name].data) - _co(keys[0].data))[face, 1]
    assert np.ptp(rise) < 1e-6, name
    return float(rise[0])


def test_the_rest_face_is_eye_default(build):
    ch = _import(build(_builder()))
    keys = ch.body.data.shape_keys.key_blocks
    assert mesh.EYE_DEFAULT not in keys
    face = np.abs((_co(keys[mesh.EYE_WIDE_OPEN].data) - _co(keys[0].data))[:, 1]) > 1e-4
    assert face.any()
    assert _rise(keys, mesh.EYE_WIDE_OPEN, face) == pytest.approx(-0.006, abs=1e-6)  # back to the old Basis
    # An eye or gag pattern puts the face where it did, so it moves it less from the new Basis.
    assert _rise(keys, "Eye Happy", face) == pytest.approx(0.001 - 0.006, abs=1e-6)
    assert _rise(keys, "Gag eyes", face) == pytest.approx(0.005 - 0.006, abs=1e-6)
    # Any other key moves it as far as it did.
    assert _rise(keys, "Mouth Default", face) == pytest.approx(0.003, abs=1e-6)
    np.testing.assert_allclose(_co(ch.body.data.vertices), _co(keys[0].data), atol=1e-7)


def test_eye_wide_open_is_among_the_eye_keys(build):
    ch = _import(build(_builder()))
    names = [k.name for k in ch.body.data.shape_keys.key_blocks]
    eyes = [n for n in names if n.startswith("Eye ")]
    assert eyes == sorted(eyes) and mesh.EYE_WIDE_OPEN in eyes
    assert names.index(eyes[-1]) - names.index(eyes[0]) == len(eyes) - 1


def test_a_frozen_face_keeps_its_basis(build):
    """With Freeze Shape Keys the Basis already holds the maker's face (ADR 0064)."""
    b = _builder()
    files = b.files()
    files["manifest.json"]["options"]["enabled_shape_keys"] = True
    ch = _import(build(b, files))
    keys = ch.body.data.shape_keys.key_blocks
    assert mesh.EYE_DEFAULT in keys and mesh.EYE_WIDE_OPEN not in keys


def test_a_bundle_without_eye_default_is_unchanged(build):
    ch = _import(build())
    keys = ch.body.data.shape_keys.key_blocks
    assert mesh.EYE_WIDE_OPEN not in keys
    face = np.abs((_co(keys["Eye Happy"].data) - _co(keys[0].data))[:, 1]) > 1e-4
    assert _rise(keys, "Eye Happy", face) == pytest.approx(0.001, abs=1e-6)


def test_a_part_gets_the_patterns_that_moved_nothing_on_it(build):
    """The tears have "Eye Default" (2 mm, their 2nd expression) but no "Eye Happy": with Eye Happy
    the game shows them where the old Basis had them."""
    b = _builder()
    b.add_expression("cf_O_namida_L", "Eye Default", "eye", game_name="デフォルト")
    ch = _import(build(b))
    keys = ch.tears.data.shape_keys.key_blocks
    assert mesh.EYE_DEFAULT not in keys
    tears = np.abs((_co(keys[mesh.EYE_WIDE_OPEN].data) - _co(keys[0].data))[:, 1]) > 1e-4
    assert _rise(keys, mesh.EYE_WIDE_OPEN, tears) == pytest.approx(-0.002, abs=1e-6)
    assert _rise(keys, "Eye Happy", tears) == pytest.approx(-0.002, abs=1e-6)
    assert _rise(keys, "Tears big", tears) == pytest.approx(0.001, abs=1e-6)


def test_the_offsets_are_averaged_with_their_mirror_partners():
    """The game's Eye Default is a few micrometres off mirror-symmetric; the averaged offsets keep the
    new Basis an exact mirror image (ADR 0049)."""
    a, b = object(), object()
    positions = {a: np.array([[0.01, 0.0, 0.0], [-0.01, 0.0, 0.0], [0.0, 0.0, 1.0]]), b: np.array([[0.02, 0.0, 0.0]])}
    deltas = {a: np.array([[0.001, 0.002, 0.0], [0.0, 0.004, 0.0], [0.003, 0.0, 0.0]]), b: np.array([[0.0, 1.0, 0.0]])}
    out = mesh._mirror_average([a, b], positions, deltas)
    np.testing.assert_allclose(out[a], [[0.0005, 0.003, 0.0], [-0.0005, 0.003, 0.0], [0.0, 0.0, 0.0]])
    np.testing.assert_allclose(out[b], deltas[b])  # no partner: unchanged
