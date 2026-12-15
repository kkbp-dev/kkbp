"""An alpha material whose main texture is only cut-outs is drawn dithered on KK and KKS, so a shoe
or glove doesn't show its far side through its near one; real partial alpha stays blended (ADR 0075)."""

import pytest

from bundle_builder import BundleBuilder
from conftest import kkbp, submodule

character = submodule("character")
settings = submodule("settings")

SOLID, HALF = (255, 255, 255, 255), (255, 255, 255, 128)


@pytest.fixture(autouse=True)
def no_preferences(monkeypatch):
    monkeypatch.setattr(settings, "option_defaults", lambda: {})


def _clothes(b, id, alpha):
    b.add_material(id, blend_mode="alpha", shader="xukmi/MainAlphaPlus", textures=[
        b.add_texture("_MainTex", role="main", color=alpha),
        b.add_texture("_MainTex", role="main", variant="light", color=HALF),  # bakes are filtered: never decide
        b.add_texture("_MainTex", role="main", variant="dark", color=HALF)])
    b.add_mesh(f"o_{id}", [id], outfit=0, bone="cf_j_spine01")


@pytest.mark.parametrize("game", ["KK", "KKS", "SVS"])
def test_cut_out_alpha_is_dithered_and_partial_alpha_blended(build, game):
    b = BundleBuilder(game)
    _clothes(b, "shoes", SOLID)
    _clothes(b, "sheer", HALF)
    result = kkbp.api.import_bundle(build(b), hooks=[])
    assert result.ok, f"{result.failed_step}: {result.error}"
    ch = character.Character(result.character_key)
    assert ch.material("shoes").surface_render_method == "DITHERED"
    assert ch.material("sheer").surface_render_method == ("DITHERED" if game == "SVS" else "BLENDED")
    assert ch.material("shoes").use_transparent_shadow
