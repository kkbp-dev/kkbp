"""Outlines on the builder's Character (golden samples: run.py hooks --each)."""

import bpy
import pytest

from bundle_builder import BundleBuilder
from conftest import kkbp, submodule

templates = submodule("templates")
character = submodule("character")
outlines = submodule("builtin.outlines")


def _baked(game="KK"):
    """The default Character with a baked face, hair and shirt, so they get Light Dark templates."""
    b = BundleBuilder(game)
    materials = {m["id"]: m for m in b.materials}
    for id in ("cf_m_face_00", "c_m_hair_00", "ct_top_shirt"):
        materials[id]["textures"] += [b.add_texture("_MainTex", role="main", variant="light"),
                                      b.add_texture("_MainTex", role="main", variant="dark")]
    materials["ct_top_shirt"]["blend_mode"] = "glasses"
    return b


def _import(build, game="KK", **options):
    result = kkbp.api.import_bundle(build(_baked(game)), options=options, hooks=["Outlines"])
    assert result.ok and result.hooks[0].status == "ran", result.hooks
    return character.Character.for_tool(bpy.context)


def _slots(obj):
    return [s.material.name for s in obj.material_slots]


def test_the_nsfw_part_gets_an_outline(build):
    """ADR 0074: the NSFW Part is outlined like the hair and clothes."""
    b = _baked()
    b.add_material("cm_m_dankon", textures=[b.add_texture("_MainTex", role="main", variant="light"),
                                            b.add_texture("_MainTex", role="main", variant="dark")])
    b.add_mesh("o_dankon", ["cm_m_dankon"], nsfw=True)
    result = kkbp.api.import_bundle(build(b), hooks=["Outlines"])
    assert result.ok and result.hooks[0].status == "ran", result.hooks
    nsfw = character.Character(result.character_key).parts("nsfw")[0]
    assert nsfw.modifiers["Outline Modifier"].type == "SOLIDIFY"
    assert "Outline cm_m_dankon" in _slots(nsfw)


def test_body_gets_a_face_and_a_body_outline(build):
    ch = _import(build)
    body = ch.body
    modifier = body.modifiers["Outline Modifier"]
    assert modifier.type == "SOLIDIFY" and modifier.use_flip_normals and modifier.material_offset == 4
    assert _slots(body)[-2:] == ["Outline cf_m_face_00", "Outline cf_m_body"]
    face = bpy.data.materials["Outline cf_m_face_00"]
    assert templates.texture(face, "main", "light").image.name == "Template: BlackWithAlpha"
    assert templates.texture(face, "alpha_mask").image.name == "KK OutlineMask.png"
    assert templates.param(face, "force_visibility").default_value == 2
    assert face.use_backface_culling and face[outlines.OUTLINE] == "cf_m_face_00"
    assert ch.material("cf_m_face_00").name == "cf_m_face_00"  # the outline doesn't take the Id


def test_textured_materials_get_their_own_outline(build):
    ch = _import(build)
    shirt = ch.outfits[0]
    assert _slots(shirt) == ["ct_top_shirt", "Outline ct_top_shirt", f"Outline {shirt.name}"]
    own = bpy.data.materials["Outline ct_top_shirt"]
    assert not templates.param(own, "light").is_linked
    assert tuple(templates.param(own, "light").default_value) == (0.0, 0.0, 0.0, 1.0)
    assert not templates.param(own, "light_alpha").is_linked  # glasses: no alpha on the outline
    assert shirt.modifiers["Outline Modifier"].material_offset == 1
    assert "Outline Modifier" in ch.hairs[0].modifiers


def test_svs_face_gets_the_svs_mask(build):
    _import(build, "SVS")
    face = next(m for m in bpy.data.materials if m.name.startswith("Outline cf_m_face_00"))
    assert templates.texture(face, "alpha_mask").image.name == "SVS OutlineMask.png"


def test_no_outlines_with_cycles(build):
    result = kkbp.api.import_bundle(build(_baked()), options={"convert_shaders": "cycles"}, hooks=["Outlines"])
    assert result.hooks[0].status == "ran"
    assert "Outline Modifier" not in character.Character.for_tool(bpy.context).body.modifiers


def test_a_body_without_uvs_keeps_the_whole_thickness(build):
    # The builder's meshes have no UV maps, so there is nothing to read the face mask through: only
    # the eyes, which the game draws without an outline, lose their thickness.
    body = _import(build, "SVS").body
    weights = _thickness(body)
    eyes = _vertices(body, outlines.NO_OUTLINE_ROLES)
    assert eyes and all(weights[v] == 1.0 for v in range(len(weights)) if v not in eyes)


def test_thinning_follows_the_mask_on_face_vertices_only():
    # Two quads side by side: the left uses the face material, the right another. The mask is white
    # (no outline) on its left half, black on its right half.
    mesh = bpy.data.meshes.new("thin")
    mesh.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (2, 0, 0), (2, 1, 0)], [],
                     [(0, 1, 2, 3), (1, 4, 5, 2)])
    face, other = bpy.data.materials.new("thin face"), bpy.data.materials.new("thin other")
    mesh.materials.append(face)
    mesh.materials.append(other)
    mesh.polygons[1].material_index = 1
    uv = mesh.uv_layers.new(name=outlines.UV_MAP)
    # Face quad: corners 0 and 3 in the white half, 1 and 2 in the black half. The other quad's UVs
    # are all in the white half, which must not matter.
    for loop, at in zip(mesh.polygons[0].loop_indices, [(0.1, 0.1), (0.9, 0.1), (0.9, 0.9), (0.1, 0.9)]):
        uv.data[loop].uv = at
    for loop in mesh.polygons[1].loop_indices:
        uv.data[loop].uv = (0.1, 0.5)
    obj = bpy.data.objects.new("thin", mesh)
    bpy.context.scene.collection.objects.link(obj)
    mask = bpy.data.images.new("thin mask", 2, 1)
    mask.pixels[:] = [1, 1, 1, 1, 0, 0, 0, 1]
    modifier = obj.modifiers.new("Outline Modifier", "SOLIDIFY")

    outlines._thin_where_masked(obj, face, mask, modifier)

    group = obj.vertex_groups[outlines.THICKNESS_GROUP]
    weights = [group.weight(i) for i in range(6)]
    assert weights == [0.0, 1.0, 1.0, 0.0, 1.0, 1.0]
    assert modifier.vertex_group == group.name and modifier.thickness_vertex_group == 0.0


def _thickness(body):
    """Each of Body's vertices' weight in the outline's thickness group: 1 where it has none."""
    group = body.vertex_groups.get(outlines.THICKNESS_GROUP)
    weights = [1.0] * len(body.data.vertices)
    if group is not None:
        for v in body.data.vertices:
            weights[v.index] = next((g.weight for g in v.groups if g.group == group.index), 1.0)
    return weights


def _vertices(body, roles):
    """The vertices of Body's faces whose material has one of `roles`."""
    slots = {i for i, s in enumerate(body.material_slots)
             if s.material is not None and s.material.get(character.ROLE) in roles}
    return {v for p in body.data.polygons if p.material_index in slots for v in p.vertices}


@pytest.mark.parametrize("game", ["KK", "SVS"])
def test_the_eyes_have_no_outline(build, game):
    # The games draw the eyes with shaders that have no outline pass (ADR 0070).
    body = _import(build, game).body
    weights = _thickness(body)
    eyes = _vertices(body, ("eye_l", "eye_r"))
    assert eyes and all(weights[v] == 0.0 for v in eyes)
    others = _vertices(body, ("face", "body")) - eyes
    assert others and all(weights[v] == 1.0 for v in others)
    assert body.modifiers["Outline Modifier"].vertex_group == outlines.THICKNESS_GROUP


def test_a_vertex_shared_with_an_outlined_face_keeps_its_thickness():
    # Two quads sharing an edge: the left one an eye's, the right one the face's.
    mesh = bpy.data.meshes.new("shared")
    mesh.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (2, 0, 0), (2, 1, 0)], [],
                     [(0, 1, 2, 3), (1, 4, 5, 2)])
    eye, face = bpy.data.materials.new("shared eye"), bpy.data.materials.new("shared face")
    eye[character.ROLE], face[character.ROLE] = "eye_l", "face"
    mesh.materials.append(eye)
    mesh.materials.append(face)
    mesh.polygons[1].material_index = 1
    obj = bpy.data.objects.new("shared", mesh)
    bpy.context.scene.collection.objects.link(obj)
    modifier = obj.modifiers.new("Outline Modifier", "SOLIDIFY")

    outlines._no_outline_where_the_games_draw_none(obj, modifier)

    assert _thickness(obj) == [0.0, 1.0, 1.0, 0.0, 1.0, 1.0]
    assert modifier.vertex_group == outlines.THICKNESS_GROUP and modifier.thickness_vertex_group == 0.0


def test_no_outline_keeps_the_face_masks_thinning():
    # A face vertex the mask thinned to 0.25 keeps that weight; an eye vertex goes to 0.
    mesh = bpy.data.meshes.new("both")
    mesh.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (2, 0, 0), (3, 0, 0), (3, 1, 0)], [],
                     [(0, 1, 2, 3), (4, 5, 6)])
    face, eye = bpy.data.materials.new("both face"), bpy.data.materials.new("both eye")
    face[character.ROLE], eye[character.ROLE] = "face", "eyeline_lower"
    mesh.materials.append(face)
    mesh.materials.append(eye)
    mesh.polygons[1].material_index = 1
    obj = bpy.data.objects.new("both", mesh)
    bpy.context.scene.collection.objects.link(obj)
    modifier = obj.modifiers.new("Outline Modifier", "SOLIDIFY")
    group = obj.vertex_groups.new(name=outlines.THICKNESS_GROUP)
    group.add(range(7), 1.0, "REPLACE")
    group.add([0], 0.25, "REPLACE")
    modifier.vertex_group = group.name

    outlines._no_outline_where_the_games_draw_none(obj, modifier)

    assert _thickness(obj) == [0.25, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0]
    assert len(obj.vertex_groups) == 1


@pytest.mark.parametrize("sample", ["kk", "kks", "svs"])
def test_body_draws_no_outline_where_the_game_draws_none(sample, golden_import):
    _, ch = golden_import(sample, hooks=["Outlines"])
    body = ch.body
    weights = _thickness(body)
    none = _vertices(body, outlines.NO_OUTLINE_ROLES)
    assert none and all(weights[v] == 0.0 for v in none)
    if sample != "svs":  # SVS's face mask thins the face around the eyes (ADR 0033)
        rest = set(range(len(weights))) - none
        assert all(weights[v] == 1.0 for v in rest)


@pytest.mark.parametrize("game, expected", [("KK", []), ("SVS", ["SVS OutlineMask.png"])])
def test_only_a_thinning_mask_thins_the_outline(build, monkeypatch, game, expected):
    # KK's eyelines sit on the face, so the face mask doesn't thin KK's face around the eyes.
    thinned = []
    monkeypatch.setattr(outlines, "_thin_where_masked", lambda body, face, mask, modifier: thinned.append(mask.name))
    _import(build, game)
    assert thinned == expected


@pytest.mark.parametrize("sample", ["kk", "kks", "svs"])
def test_the_face_outline_is_black_in_every_bake(sample, golden_import):
    """The face's outline is a copy of its material: each baked version of the main texture in it is
    black, the bakes without eyeshadow too, or the outline would turn to skin as the Gag eyes key
    fades to them."""
    _, ch = golden_import(sample, hooks=["Outlines"])
    face = ch.materials(roles="face")[0]
    assert templates.texture(face, "main", "light_no_eyeshadow") is not None
    outline = next(s.material for s in ch.body.material_slots
                   if s.material is not None and s.material.get(outlines.OUTLINE) == face[character.ID])
    black = templates.texture(outline, "main", "light").image
    assert character.KEY not in black
    for slot in templates.template_of(outline).textures:
        if slot.startswith("main."):
            assert templates.texture_node(outline, slot).image == black, slot
