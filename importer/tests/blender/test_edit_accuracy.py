"""How close an unedited edit material comes to the game (ADR 0026).

For every editable material of the kk, kks and svs Golden Samples (copies), edit it with the profile's
default saturation, bake light and dark as Save does without saving, and compare each bake with the
bundle's own `main.light` and `main.dark`: the mean absolute difference per channel, on the
sRGB-encoded values, over pixels opaque in both. Each Game's numbers go to
`importer/tests/.work/edit-accuracy/<game>.json`; the test fails if a material is further from the
game than `importer/tests/data/edit_accuracy.json` records (with a small margin for render noise).
Re-record after a template change that brings a material closer, on the minimum build alone (the
numbers ADR 0041 gives; other builds bake a few thousandths apart, within the margin); the legacy
templates' numbers are in ADR 0041.

    python3 importer/tests/blender/launch.py -k edit_accuracy
    KKBP_RECORD_EDIT_ACCURACY=1 KKBP_BLENDER_LATEST=<the min build> python3 importer/tests/blender/launch.py -k edit_accuracy
"""

import json
import os
from pathlib import Path

import bpy
import numpy as np
import pytest

from conftest import REPO, submodule

edit_material = submodule("tools.edit_material")
shading = submodule("shading")
bake = submodule("tools.bake")
profiles = submodule("profiles")

RECORD = REPO / "importer" / "tests" / "data" / "edit_accuracy.json"
REPORT = REPO / "importer" / "tests" / ".work" / "edit-accuracy"
MARGIN = 0.01  # bakes of the same material differ this little between runs


def _pixels(image):
    w, h = image.size
    px = np.empty(w * h * 4, dtype=np.float32)
    image.pixels.foreach_get(px)
    return px.reshape(h, w, 4)


def _load(path):
    image = bpy.data.images.load(str(path), check_existing=False)
    image.colorspace_settings.name = "sRGB"
    return image


def difference(baked, reference):
    """Mean absolute difference per channel over pixels opaque in both, after bringing the bake to
    the reference's size. Image.pixels gives an 8-bit sRGB image's values as stored (sRGB-encoded)."""
    if tuple(baked.size) != tuple(reference.size):
        baked = baked.copy()
        baked.scale(*reference.size)
    a, b = _pixels(baked), _pixels(reference)
    opaque = (a[..., 3] > 0.5) & (b[..., 3] > 0.5)
    if not opaque.any():
        return None
    return float(np.abs(a[..., :3] - b[..., :3])[opaque].mean())


def measure(ch, saturate=None, log=lambda *_: None):
    """{material id: {"light": d, "dark": d}} for every editable material of `ch`, edited with
    `saturate` (None: the profile's default)."""
    profile = profiles.get(ch.game)
    bundle = ch.bundle()
    out = {}
    for bm in bundle.materials:
        if edit_material.template_for(profile, bm) is None:
            continue
        light, dark = bm.texture("main", "light"), bm.texture("main", "dark")
        material = ch.material(bm.id)
        if light is None or dark is None or material is None:
            continue
        edit = edit_material.edit(ch, material, saturate=saturate, log=log)
        try:
            ref_light, ref_dark = _load(light.file), _load(dark.file)
            baked_light, baked_dark = bake.bake(ch, edit, f"accuracy {bm.id}", at_least=tuple(ref_light.size), log=log)
            out[bm.id] = {"template": edit[submodule("templates").TEMPLATE],
                          "light": difference(baked_light, ref_light), "dark": difference(baked_dark, ref_dark)}
        finally:
            edit_material.cancel(edit)
    return out


@pytest.mark.parametrize("game", ["kk", "kks", "svs"])
def test_unedited_edit_materials_bake_close_to_the_game(game, golden_import):
    numbers = measure(golden_import(game)[1])
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / f"{game}.json").write_text(json.dumps(numbers, indent=1, sort_keys=True) + "\n")

    recorded = json.loads(RECORD.read_text()) if RECORD.is_file() else {}
    if os.environ.get("KKBP_RECORD_EDIT_ACCURACY"):
        recorded[game] = {k: {"light": v["light"], "dark": v["dark"]} for k, v in numbers.items()}
        RECORD.write_text(json.dumps(recorded, indent=1, sort_keys=True) + "\n")
        return
    worse = []
    for mid, was in recorded.get(game, {}).items():
        now = numbers.get(mid)
        assert now is not None, f"{mid} is no longer measured"
        for kind in ("light", "dark"):
            if was[kind] is not None and now[kind] is not None and now[kind] > was[kind] + MARGIN:
                worse.append(f"{mid} {kind}: {now[kind]:.3f}, recorded {was[kind]:.3f}")
    assert not worse, "edit materials further from the game:\n" + "\n".join(worse)


@pytest.mark.parametrize("game", ["kk", "kks"])
def test_the_games_own_colours_bake_close_to_the_game_too(game, golden_import):
    """ADR 0056: by default KK's and KKS's templates take Shown Colours, which the test above bakes.
    With the menu Off they take the game's own colours, as they did before Shown Colours, and bake as
    recorded too."""
    numbers = measure(golden_import(game)[1], saturate=False)
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / f"{game}.game-colours.json").write_text(json.dumps(numbers, indent=1, sort_keys=True) + "\n")
    recorded = json.loads(RECORD.read_text())[game]
    worse = [f"{mid} {kind}: {numbers[mid][kind]:.3f}, recorded {was[kind]:.3f}"
             for mid, was in recorded.items() for kind in ("light", "dark")
             if was[kind] is not None and numbers[mid][kind] is not None and numbers[mid][kind] > was[kind] + MARGIN]
    assert not worse, "edit materials with the game's own colours further from the game:\n" + "\n".join(worse)


def test_the_inverse_grade_table_inverts_the_grade():
    """`Lut_TimeDay inverse.exr` (importer/tools/make_ungrade_lut.py) holds, for each colour on the
    grid, one the grade turns into it."""
    images = REPO / "importer" / "library-src" / "images"
    lut, inverse = (_pixels(_load_data(images / name)) for name in ("Lut_TimeDay.png", "Lut_TimeDay inverse.exr"))
    assert inverse.shape == lut.shape == (32, 1024, 4)
    grid = np.linspace(0, 1, 32)
    r, g, b = np.meshgrid(grid, grid, grid, indexing="ij")
    held = np.stack([inverse[gi, bi * 32 + ri, :3] for ri, gi, bi in np.ndindex(32, 32, 32)]).reshape(32, 32, 32, 3)
    graded = shading.grade(held, lut)
    assert np.abs(graded - np.stack([r, g, b], -1)).max() < 1e-4


@pytest.mark.parametrize("game", ["kk", "kks"])
def test_shown_colours_give_back_the_games_colours(game, golden_import):
    """ADR 0056: every drawn colour of the Golden Samples' materials, as a Shown Colour, comes back through
    the inverse table as the game's colour, and its swatch is within a few 1/255 of the graded colour."""
    images = REPO / "importer" / "library-src" / "images"
    lut, inverse = (_pixels(_load_data(images / name)).astype(np.float64)
                    for name in ("Lut_TimeDay.png", "Lut_TimeDay inverse.exr"))
    ch = golden_import(game)[1]
    profile = profiles.get(ch.game)
    colours = set()
    for bm in ch.bundle().materials:
        name = edit_material.template_for(profile, bm)
        for c in profile.edit.colors.get(name, ()) if name else ():
            colour = edit_material._color(bm, c.sources) if c.how == "shown" else None
            if colour is not None:
                colours.add(tuple(colour[:3]))
    assert colours
    for colour in colours:
        shown = np.array(shading.shown_color(colour, lut, inverse)[:3])  # linear
        encoded = np.where(shown <= 0.0031308, shown * 12.92, 1.055 * np.maximum(shown, 0) ** (1 / 2.4) - 0.055)
        assert np.abs(shading.grade(encoded, inverse) - np.clip(colour, 0, 1)).max() < 1e-4, colour
        assert np.abs(encoded - shading.grade(np.array(colour), lut)).max() < 10 / 255, colour


def _load_data(path):
    image = bpy.data.images.load(str(path), check_existing=False)
    image.colorspace_settings.name = "Non-Color"
    return image


@pytest.mark.parametrize("game", ["kk", "kks"])
def test_the_face_layers_are_drawn_once(game, golden_import):
    """The game clamps the cheek, lip, paints and mole (their textures' wrap mode), so each covers only
    its own patch of the face. Repeated, the cheek showed again on the forehead, above the eyeshadow and
    below the nose: faint, so the mean above hardly moved, but many pixels clearly off the game's bake
    (KK 4.3%, KKS 5.6%, against 1.0% and 2.4% clamped; the rest is where the template approximates)."""
    ch = golden_import(game)[1]
    templates = submodule("templates")
    bm = next(m for m in ch.bundle().materials if m.role == "face")
    edit = edit_material.edit(ch, ch.material(bm.id), log=lambda *_: None)
    try:
        for slot in ("texture4", "texture5", "texture3", "texture7", "texture6"):
            assert templates.texture_node(edit, slot).extension == "EXTEND", slot
        reference = _load(bm.texture("main", "light").file)
        baked, _ = bake.bake(ch, edit, f"layers {bm.id}", at_least=tuple(reference.size), log=lambda *_: None)
    finally:
        edit_material.cancel(edit)
    if tuple(baked.size) != tuple(reference.size):
        baked = baked.copy()
        baked.scale(*reference.size)
    a, b = _pixels(baked), _pixels(reference)
    opaque = (a[..., 3] > 0.5) & (b[..., 3] > 0.5)
    off = (np.abs(a[..., :3] - b[..., :3]).max(-1) > 12 / 255)[opaque].mean()
    assert off < 0.03, f"{off:.2%} of the face is more than 12/255 off the game's bake"


def test_the_body_paints_are_clamped_and_its_tan_repeats(golden_import):
    """The game clamps the body paints and repeats the tan, which covers the whole body."""
    ch = golden_import("kk")[1]
    templates = submodule("templates")
    bm = next(m for m in ch.bundle().materials if m.role == "body")
    edit = edit_material.edit(ch, ch.material(bm.id), log=lambda *_: None)
    try:
        assert templates.texture_node(edit, "texture3").extension == "EXTEND"
        assert templates.texture_node(edit, "texture6").extension == "EXTEND"
        assert templates.texture_node(edit, "texture4").extension == "REPEAT"
    finally:
        edit_material.cancel(edit)


def test_svs_clothes_composite_their_create_material(golden_import):
    """With a create material in the bundle (Schema Version 1.3), an SVS clothing edit material
    composites it in nodes rather than taking the composited texture (ADR 0051)."""
    ch = golden_import("svs")[1]
    templates = submodule("templates")
    bm = next(m for m in ch.bundle().materials if m.shader == "LIF/lif_main_cloth" and m.create is not None)
    edit = edit_material.edit(ch, ch.material(bm.id), log=lambda *_: None)
    try:
        assert templates.param(edit, "use_create").default_value == 1.0
        filled = set(edit[edit_material.FILLED])
        assert {"create_main", "create_mask", "create"} <= filled
        assert templates.param(edit, "create_main_color1").default_value[:3] != (1.0, 1.0, 1.0)
    finally:
        edit_material.cancel(edit)


def test_saving_the_svs_face_bakes_it_again_without_its_eyeshadow(golden_import):
    """The face composites its create material (Schema Version 1.3), so Save bakes it a second time
    with the eyeshadow left out, into the Light Dark Face's no-eyeshadow pair (ADR 0046, 0050), close
    to the game's own."""
    ch = golden_import("svs")[1]
    templates = submodule("templates")
    no_eyeshadow = submodule("bundle.rules").NO_EYESHADOW
    bm = next(m for m in ch.bundle().materials if m.role == "face")
    material = ch.material(bm.id)
    before = {v: templates.texture(material, "main", v).image for v in ("light", *no_eyeshadow)}
    edit = edit_material.edit(ch, material, log=lambda *_: None)
    assert templates.param(edit, "separates_eyeshadow").default_value == 1.0
    source = edit_material.save(ch, edit, log=lambda *_: None)
    after = {v: templates.texture(source, "main", v).image for v in before}
    assert all(after[v] is not before[v] for v in before)
    for v in no_eyeshadow:
        assert difference(after[v], _load(bm.texture("main", v).file)) < 0.01
    assert np.abs(_pixels(after["light"]) - _pixels(after["light_no_eyeshadow"])).max() > 0.05
