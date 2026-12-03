"""Export prep on a copy of the KK golden sample imported with the FK armature, and the import for
FBX export (ADR 0063). It works on the Character itself."""

import bpy
import pytest

from conftest import submodule

character = submodule("character")
export_prep = submodule("tools.export_prep")
atlas = submodule("tools.export_prep.atlas")
export_ready = submodule("export_ready")
joint_corrections = submodule("joint_corrections")
settings = submodule("settings")
templates = submodule("templates")


@pytest.fixture(autouse=True)
def no_preferences(monkeypatch):
    monkeypatch.setattr(settings, "option_defaults", lambda: {})


@pytest.fixture
def ch(golden_import):
    return golden_import("kk", hooks=["Outlines"])[1]


def _meshes(ch):
    return [o for o in ch.parts() if o.type == "MESH"]


def _faces(obj):
    """The material on each face, before export prep changes the slots."""
    return [obj.material_slots[p.material_index].material for p in obj.data.polygons]


@pytest.mark.parametrize("target, bones", [
    ("vrm", {"Hips", "Spine", "Left arm", "Left ankle"}),
    ("unreal", {"pelvis", "spine_01", "upperarm_l", "calf_l", "foot_l"}),
    ("koikatsu", {"cf_j_hips", "cf_j_arm00_L", "cf_n_height"}),
])
def test_targets_name_the_bones(ch, target, bones):
    export_prep.prep(ch, target, "simple", "later", log=lambda m: None)
    assert bones <= set(ch.armature.data.bones.keys())
    path = ch.collection.exporters[0].export_properties.filepath
    assert path.endswith(".fbx") and "kkbp_blender_export" in path
    assert ch.armature[export_ready.TARGET] == target and not export_ready.is_atlased(ch)


def test_very_simple_merges_the_face_and_vrm_drops_the_hips(ch):
    before = len(ch.armature.data.bones)
    export_prep.prep(ch, "vrm", "very_simple", "later", log=lambda m: None)
    bones = ch.armature.data.bones
    assert len(bones) < before and "cf_J_FaceBase" not in bones and "Left Eye" in bones
    assert bones["Hips"].parent is None and bones["Spine"].parent.name == "Hips"


def test_the_atlas_is_made_on_the_character_one_per_object(ch):
    assert any(m.type == "SOLIDIFY" for o in _meshes(ch) for m in o.modifiers)  # the Character has outlines
    collection = export_prep.prep(ch, "no_change", "none", "atlas", log=lambda m: None)
    assert collection == ch.collection and not bpy.data.collections.get(f"{ch.name} export")
    outfit = ch.outfits[0]
    lights = {atlas.shown(s.material, "main.light") for s in outfit.material_slots
              if s.material and s.material.get(atlas.ATLAS_OF)}
    assert len(lights) == 1 and None not in lights
    folder = ch.bundle().path / "kkbp_blender_export" / "fbx_textures"
    assert folder.is_dir() and not list(ch.bundle().cache_dir("atlas").glob("*.png"))
    # The dark atlas is a file for other programs; no atlas material shows it (ADR 0050).
    assert list(folder.glob("* main.dark.png")) and not [i for i in bpy.data.images if i.filepath.endswith("main.dark.png")]
    # No outlines: no Solidify modifier, no outline material.
    assert not any(m.type == "SOLIDIFY" for o in _meshes(ch) for m in o.modifiers)
    assert not any(s.material and s.material.get(atlas.OUTLINE) for o in _meshes(ch) for s in o.material_slots)
    assert export_ready.is_ready(ch) and ch.armature[export_ready.ATLASED] == "atlas"


def test_the_joint_corrections_rig_comes_off_and_the_bones_stay(ch):
    tagged = joint_corrections.tagged_bones(ch.armature)
    assert tagged and joint_corrections.has_corrections(ch.armature)
    export_prep.prep(ch, "koikatsu", "none", "later", log=lambda m: None)
    bones = ch.armature.data.bones
    assert not joint_corrections.has_corrections(ch.armature)
    assert not [b for b in bones if b.name.startswith(joint_corrections.PREFIX)]
    assert not [c for pb in ch.armature.pose.bones for c in pb.constraints]
    assert set(tagged.values()) <= set(bones.keys())  # the koikatsu target keeps the game's names


def _atlas_materials(collection):
    return {s.material for o in collection.all_objects if o.type == "MESH" for s in o.material_slots
            if s.material and s.material.get(atlas.ATLAS_OF)}


def test_an_atlas_material_is_a_principled_bsdf_the_fbx_exporter_reads(ch):
    """ADR 0050: Blender's FBX exporter finds a material's textures through this wrapper,
    which sees only a Principled BSDF in the material's own tree."""
    from bpy_extras.node_shader_utils import PrincipledBSDFWrapper

    collection = export_prep.prep(ch, "no_change", "none", "atlas", log=lambda m: None)
    materials = _atlas_materials(collection)
    assert materials and not any(m.get(templates.TEMPLATE) for m in materials)
    with_normal = 0
    for material in materials:
        wrapper = PrincipledBSDFWrapper(material, is_readonly=True)
        light = atlas.shown(material, "main.light")
        assert light is not None and light.packed_file is not None
        assert wrapper.base_color_texture.image == light and wrapper.alpha_texture.image == light, material.name
        normal = atlas.shown(material, "normal")
        if normal is not None:
            with_normal += 1
            assert wrapper.normalmap_texture.image == normal and normal.colorspace_settings.name == "Non-Color"
    assert with_normal
    for obj in [o for o in collection.all_objects if o.type == "MESH"]:
        used = [s.material for s in obj.material_slots]
        assert len(used) == len(set(used)), obj.name  # one slot per material


def test_the_materials_of_an_atlas_are_merged_by_render_method(ch):
    """An atlas gets one material for its dithered materials and one for its blended ones, and every
    face keeps its material's render method."""
    body = ch.body
    before = _faces(body)
    export_prep.prep(ch, "no_change", "none", "atlas", log=lambda m: None)
    atlased = {s.material for s in body.material_slots if s.material and s.material.get(atlas.ATLAS_OF)}
    assert {m.surface_render_method for m in atlased} == {"DITHERED", "BLENDED"}
    assert len(atlased) == 2 and {m.name for m in atlased} == {f"{atlas._safe(body.name)} Atlas", f"{atlas._safe(body.name)} Atlas Blended"}
    for polygon, original in zip(body.data.polygons, before):
        now = body.material_slots[polygon.material_index].material
        if now in atlased:
            assert now.surface_render_method == original.surface_render_method, original.name
            assert original[character.ID] in atlas.sources(now)


def test_the_fbx_holds_the_atlases(ch, tmp_path):
    """The collection's exporter embeds the light and normal atlases in the FBX."""
    collection = export_prep.prep(ch, "no_change", "none", "atlas", log=lambda m: None)
    exporter = collection.exporters[0]
    assert exporter.export_properties.embed_textures and exporter.export_properties.path_mode == "COPY"
    path = tmp_path / "model.fbx"
    exporter.export_properties.filepath = str(path)
    with bpy.context.temp_override(collection=collection):
        assert bpy.ops.collection.exporter_export(index=0) == {"FINISHED"}
    fbx = path.read_bytes()
    shown = {i for m in _atlas_materials(collection) for i in (atlas.shown(m, "main.light"), atlas.shown(m, "normal"))
             if i is not None}
    assert len(shown) > 2
    for image in shown:
        assert bytes(image.packed_file.data) in fbx, image.name
    assert not list(tmp_path.glob("*.png"))  # embedded, not copied beside the FBX


def test_atlas_without_the_eyes_gives_them_a_simple_material_of_their_own(ch):
    collection = export_prep.prep(ch, "no_change", "none", "skip_eyes", log=lambda m: None)
    eyes = {m[character.ID]: m for m in ch.materials(roles=["eye_l", "eye_r"])}
    simple = [m for m in _atlas_materials(collection) if m[atlas.ATLAS_OF] in eyes]  # one source each
    assert len(simple) == len(eyes) == 2
    for material in simple:
        assert material.name.endswith(" Simple")
        assert atlas.shown(material, "main.light") == templates.texture(eyes[material[atlas.ATLAS_OF]], "main", "light").image


def test_the_face_atlas_holds_one_of_its_two_bakes(ch):
    """ADR 0046: the atlas holds the face's bake with eyeshadow or the one without, by its Eyeshadow
    input, and no bake in the face's own UV layout is left in the copy."""
    face = ch.materials(roles="face")[0]
    bakes = {templates.texture(face, "main", v).image for v in ("light", "dark", "light_no_eyeshadow", "dark_no_eyeshadow")}
    collection = export_prep.prep(ch, "no_change", "none", "atlas", log=lambda m: None)
    copy = next(m for m in _atlas_materials(collection) if face[character.ID] in atlas.sources(m))
    images = {n.image for n in copy.node_tree.nodes if n.type == "TEX_IMAGE"}
    assert images and not images & bakes


def test_an_atlas_over_the_cap_is_split_into_several(ch):
    """Body's atlas would be 8192 px, so under a 4096 px limit its materials go into several
    atlases, none scaled down, and the UVs land inside them."""
    sizes = {m.name: tuple(m.node_tree.nodes["tex.main.light"].image.size) for m in bpy.data.materials
             if m.get("kkbp_id") and "tex.main.light" in m.node_tree.nodes and m.node_tree.nodes["tex.main.light"].image}
    said = []
    body = ch.body
    before = _faces(body)
    export_prep.prep(ch, "no_change", "none", "atlas", log=said.append, max_atlas=4096)
    atlas_slots = {i: s.material for i, s in enumerate(body.material_slots)
                   if s.material and s.material.get(atlas.ATLAS_OF)}
    images = {atlas.shown(m, "main.light") for m in atlas_slots.values()}
    assert len(images) > 1 and all(max(i.size) <= 4096 for i in images), [tuple(i.size) for i in images]
    assert any("atlases" in line and "4096 px" in line for line in said), said
    # Not scaled down: a material's texture takes as many atlas pixels as it has.
    uv = body.data.uv_layers["uv_main"].data
    by_original = {}
    for p in body.data.polygons:
        if p.material_index in atlas_slots:
            by_original.setdefault(before[p.index].name, []).extend(p.loop_indices)
    for name, loops in by_original.items():
        if not name.startswith(("cf_m_face_00", "cf_m_body")):
            continue  # the tongue's UVs go below 0, which no atlas, split or not, makes room for
        coords = [uv[i].uv for i in loops]
        box = (min(c.x for c in coords), max(c.x for c in coords), min(c.y for c in coords), max(c.y for c in coords))
        assert -1e-4 <= box[0] and box[1] <= 1 + 1e-4 and -1e-4 <= box[2] and box[3] <= 1 + 1e-4, (name, box, said)
    face_id = ch.materials(roles="face")[0][character.ID]
    face = next(m for m in atlas_slots.values() if face_id in atlas.sources(m))
    assert sizes["cf_m_face_00"] == (4096, 4096)
    assert tuple(atlas.shown(face, "main.light").size) == (4096, 4096)  # an atlas of its own
    names = sorted(i.filepath.replace("\\", "/").rsplit("/", 1)[-1] for i in images)
    assert names[0].endswith(" 1 main.light.png") and names[1].endswith(" 2 main.light.png"), names


def test_the_operator_offers_the_atlas_sizes():
    prop = bpy.ops.kkbp.export_prep.get_rna_type().properties["atlas_size"]
    assert [i.identifier for i in prop.enum_items] == ["2048", "4096", "8192", "16384"]
    assert prop.default == "8192"


def test_a_rigged_character_is_refused(ch):
    ch.add_part(bpy.data.objects.new("Rig", bpy.data.armatures.new("Rig")), "rig")
    bpy.context.scene.collection.objects.link(bpy.data.objects["Rig"])
    with pytest.raises(character.CharacterError, match="again for FBX export"):
        export_prep.prep(ch, "vrm", "simple", "later")


def test_export_prep_runs_once(ch):
    export_prep.prep(ch, "vrm", "simple", "later", log=lambda m: None)
    with pytest.raises(character.CharacterError, match="already"):
        export_prep.prep(ch, "vrm", "simple", "later")


def test_later_keeps_the_kk_shaders_until_make_atlas(ch):
    export_prep.prep(ch, "vrm", "simple", "later", log=lambda m: None)
    assert export_ready.is_ready(ch) and not export_ready.is_atlased(ch)
    assert not _atlas_materials(ch.collection) and any(s.material.get(templates.TEMPLATE)
                                                       for s in ch.body.material_slots if s.material)
    export_prep.make_atlas(ch, "atlas", log=lambda m: None)
    assert _atlas_materials(ch.collection) and export_ready.is_atlased(ch)
    with pytest.raises(character.CharacterError, match="Already atlased"):
        export_prep.make_atlas(ch, "atlas")


def test_make_atlas_needs_export_prep_first(ch):
    with pytest.raises(character.CharacterError, match="Run Export Prep first"):
        export_prep.make_atlas(ch, "atlas")


def test_no_atlas_gives_each_material_a_plain_one_of_its_own(ch):
    """With "No atlas" the FBX still has textures: each material becomes a plain Principled BSDF with
    its own light texture (ADR 0063)."""
    from bpy_extras.node_shader_utils import PrincipledBSDFWrapper

    export_prep.prep(ch, "no_change", "none", "none", log=lambda m: None)
    plain = _atlas_materials(ch.collection)
    assert plain and all(len(atlas.sources(m)) == 1 and m.name.endswith(" Simple") for m in plain)
    for material in plain:
        light = atlas.shown(material, "main.light")
        assert light is not None and PrincipledBSDFWrapper(material, is_readonly=True).base_color_texture.image == light
    assert not [s for o in _meshes(ch) for s in o.material_slots if s.material and s.material.get(templates.TEMPLATE)
                and "main.light" in templates.template_of(s.material).textures]
    assert ch.armature[export_ready.ATLASED] == "none"


def _second_outfit_mask(ch):
    """Makes the body's materials store an Outfit 01 mask beside Outfit 00's, as an import of a
    Character with two Outfits does (ADR 0055); Outfit 01's hides every pixel. The Golden Samples
    have one Outfit."""
    outfit_textures = submodule("outfit_textures")
    hidden = bpy.data.images.new("Outfit 01 mask", 4, 4, alpha=True)
    hidden.pixels[:] = [0.0, 0.0, 0.0, 1.0] * 16
    hidden.pack()
    masked = []
    for mat in ch.materials():
        node = templates.texture_node(mat, "alpha_mask") if mat.get(templates.TEMPLATE) else None
        if node is not None and node.image is not None and mat.get("kkbp_role") == "body":
            outfit_textures.store(mat, ch.key, "alpha_mask", 0, node.image)
            outfit_textures.store(mat, ch.key, "alpha_mask", 1, hidden)
            masked.append(mat)
    assert masked
    return masked


def test_make_atlas_can_follow_no_atlas(ch):
    """"No atlas" keeps the UVs and the KK materials, so Make Atlas can put them back and make an atlas."""
    body = ch.body
    uvs = [tuple(d.uv) for d in body.data.uv_layers["uv_main"].data]
    kk = {s.material for s in body.material_slots if s.material}
    export_prep.prep(ch, "no_change", "none", "none", log=lambda m: None)
    assert [tuple(d.uv) for d in body.data.uv_layers["uv_main"].data] == uvs
    plain = [s.material for s in body.material_slots if s.material and s.material.get(atlas.ATLAS_OF)]
    kept = [ch.material(atlas.sources(m)[0]) for m in plain]
    assert plain and all(m is not None and m in kk and m.use_fake_user for m in kept)  # kept for Make Atlas
    assert export_prep.cant_atlas(ch) is None
    export_prep.make_atlas(ch, "atlas", log=lambda m: None)
    atlased = {s.material for s in body.material_slots if s.material and s.material.get(atlas.ATLAS_OF)}
    assert {m.name for m in atlased} == {f"{atlas._safe(body.name)} Atlas", f"{atlas._safe(body.name)} Atlas Blended"}
    assert ch.armature[export_ready.ATLASED] == "atlas" and export_prep.cant_atlas(ch) == "Already atlased"
    assert not [m for m in ch.materials() if m.use_fake_user]


def test_every_outfits_body_atlas_is_saved_beside_the_fbx(ch):
    from PIL import Image

    _second_outfit_mask(ch)
    export_prep.prep(ch, "no_change", "none", "atlas", log=lambda m: None, body_mask="every")
    folder = ch.bundle().path / "kkbp_blender_export" / "fbx_textures"
    body = atlas._safe(ch.body.name)
    saved = sorted(folder.glob(f"{body} main.light (Outfit *).png"))
    assert [p.name for p in saved] == [f"{body} main.light (Outfit {n:02d}).png" for n in (0, 1)]
    with Image.open(saved[0]) as first, Image.open(saved[1]) as second:
        assert first.getchannel("A").tobytes() != second.getchannel("A").tobytes()
        # Outfit 01's mask hides the body, so its atlas has more transparent pixels
        assert sum(second.getchannel("A").histogram()[:128]) > sum(first.getchannel("A").histogram()[:128])
    with Image.open(folder / f"{body} main.light.png") as shown, Image.open(saved[0]) as first:
        assert shown.tobytes() == first.tobytes()  # the FBX's atlas is the shown Outfit's


def test_the_fbx_takes_hidden_outfits_too(ch, tmp_path):
    """One FBX holds every Outfit: an Outfit hidden in the Outliner is exported (ADR 0063)."""
    export_prep.prep(ch, "no_change", "none", "later", log=lambda m: None)

    def walk(layer):
        if layer.collection.get(character.KEY) == ch.key and layer.collection.get(character.OUTFIT) is not None:
            layer.hide_viewport = True
        for child in layer.children:
            walk(child)
    walk(bpy.context.view_layer.layer_collection)
    bpy.context.view_layer.update()
    outfit = ch.outfits[0]
    assert not outfit.visible_get()
    exporter = ch.collection.exporters[0]
    path = tmp_path / "model.fbx"
    exporter.export_properties.filepath = str(path)
    with bpy.context.temp_override(collection=ch.collection):
        assert bpy.ops.collection.exporter_export(index=0) == {"FINISHED"}
    assert outfit.name.encode() in path.read_bytes()


def test_no_body_mask_shows_the_skin_under_the_clothes(ch, golden_import):
    """The body's light atlas has no transparent pixels where the shown Outfit's mask hid skin."""
    from PIL import Image

    def body_alpha(c):
        image = next(atlas.shown(s.material, "main.light") for s in c.body.material_slots
                     if s.material and s.material.get(atlas.ATLAS_OF))
        with Image.open(bpy.path.abspath(image.filepath)) as picture:
            return sum(picture.getchannel("A").histogram()[:128])

    export_prep.prep(ch, "no_change", "none", "atlas", log=lambda m: None, body_mask="none")
    without = body_alpha(ch)
    other = golden_import("kk", hooks=["Outlines"])[1]
    export_prep.prep(other, "no_change", "none", "atlas", log=lambda m: None, body_mask="shown")
    assert without < body_alpha(other)


def test_separated_clothes_share_one_atlas_per_outfit(golden_import):
    _, ch = golden_import("kk", hooks=["Separate Clothing"], options={"separate_clothing": True})
    pieces = ch.outfit(0)
    pieces = [o for o in pieces if o.get("kkbp_role") == "outfit"]
    assert len(pieces) > 1
    export_prep.prep(ch, "no_change", "none", "atlas", log=lambda m: None)
    lights = {atlas.shown(s.material, "main.light") for o in pieces for s in o.material_slots
              if s.material and s.material.get(atlas.ATLAS_OF)}
    assert len(lights) == 1 and None not in lights
    assert next(iter(lights)).filepath.replace("\\", "/").rsplit("/", 1)[-1].startswith("Outfit 00 ")


def test_the_import_for_fbx_export_makes_an_export_ready_character(golden_import):
    skipped = ["Outlines", "Face cards", "Separate Eyes", "Low poly", "Sun"]
    result, ch = golden_import("kk", hooks=["Outlines", "Face cards", "Rigify", "Separate Eyes", "Export Prep",
                                            "Low poly", "Sun"],
                               options={"armature": "fbx_export", "low_poly": "medium", "use_face_cards": True,
                                        "separate_eyes": True, "use_sun": True})
    statuses = {h.name: (h.status, h.reason) for h in result.hooks}
    assert statuses["Export Prep"][0] == "ran" and statuses["Rigify"][0] == "off"
    for name in skipped:
        assert statuses[name] == ("off", "the Character is for FBX export"), name
    assert ch.rig is None and export_ready.is_ready(ch) and ch.armature[export_ready.ATLASED] == "none"
    assert "Hips" in ch.armature.data.bones  # the default target is VRM
    assert not any(m.type == "SOLIDIFY" for o in _meshes(ch) for m in o.modifiers)
    assert ch.collection.exporters


def test_the_armature_choice_switches_rigify_and_export_prep(golden_import):
    result, ch = golden_import("kk", hooks=["Rigify", "Export Prep"], options={"armature": "fk"})
    assert {h.name: h.status for h in result.hooks} == {"Rigify": "off", "Export Prep": "off"}
    assert ch.rig is None and not export_ready.is_ready(ch)


@pytest.mark.parametrize("target", ["vrm", "vrc", "unreal", "koikatsu", "no_change"])
def test_every_weight_is_on_a_bone(ch, target):
    """No vertex weight is left on a group without a bone after the renames and merges, where it
    would stop deforming in another program."""
    export_prep.prep(ch, target, "very_simple", "later", log=lambda m: None)
    bones = set(ch.armature.data.bones.keys())
    orphans = {}
    for obj in _meshes(ch):
        names = {g.index: g.name for g in obj.vertex_groups}
        for v in obj.data.vertices:
            for g in v.groups:
                if g.weight > 0 and names[g.group] not in bones:
                    orphans.setdefault(f"{obj.name}: {names[g.group]}", 0)
                    orphans[f"{obj.name}: {names[g.group]}"] += 1
    assert not orphans, orphans


def test_the_tools_panel_shows_only_the_export_buttons_that_can_run(ch):
    tools = submodule("ui.tools")

    def shown(c):
        return [idname for idname, _ in tools.export_buttons(c)]

    assert shown(None) == []
    assert shown(ch) == ["kkbp.export_prep"]  # the FK armature
    export_prep.prep(ch, "vrm", "simple", "later", log=lambda m: None)
    assert shown(ch) == ["kkbp.make_atlas", "kkbp.save_fbx"]
    export_prep.make_atlas(ch, "none", log=lambda m: None)
    assert shown(ch) == ["kkbp.make_atlas", "kkbp.save_fbx"]  # an atlas can still follow No atlas
    export_prep.make_atlas(ch, "atlas", log=lambda m: None)
    assert shown(ch) == ["kkbp.save_fbx"]


def test_a_rigify_character_shows_no_export_button(golden_import):
    tools = submodule("ui.tools")
    _, rigged = golden_import("kk", hooks=["Rigify"])
    assert tools.export_buttons(rigged) == []


def test_save_fbx_file_exports_and_opens_the_folder(ch, tmp_path, monkeypatch):
    tools = submodule("ui.tools")
    opened = []
    monkeypatch.setattr(tools, "open_folder", opened.append)
    export_prep.prep(ch, "vrm", "simple", "later", log=lambda m: None)
    path = tmp_path / "out" / "model.fbx"
    ch.collection.exporters[0].export_properties.filepath = str(path)
    bpy.context.view_layer.objects.active = ch.body
    assert bpy.ops.kkbp.save_fbx() == {"FINISHED"}
    assert path.is_file() and path.stat().st_size > 0
    assert opened == [path.parent]


@pytest.mark.parametrize("bones", ["very_simple", "none"])
def test_the_unreal_skeleton_has_the_mannequins_shape(ch, bones):
    """root > pelvis > spine_01..03 > neck_01 > head, the clavicles off spine_03, pelvis > thigh > calf >
    foot > ball, and no two bone names that Unreal, which ignores case, would take for one. With "No
    change" the game's extra bones may sit between them, as Unreal's retargeting allows: each bone's
    nearest Mannequin bone above it is checked."""
    unreal = submodule("tools.export_prep.unreal")
    export_prep.prep(ch, "unreal", bones, "later", log=lambda m: None)
    b = ch.armature.data.bones
    mannequin = set(unreal.MANNEQUIN.values())

    def parent(name):
        up = b[name].parent
        while up is not None and up.name not in mannequin:
            up = up.parent
        return up.name if up else None

    assert parent("root") is None and parent("pelvis") == "root"
    assert [parent(n) for n in ("spine_01", "spine_02", "spine_03", "neck_01", "head")] == \
        ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01"]
    for s in "lr":
        assert parent(f"clavicle_{s}") == "spine_03" and parent(f"upperarm_{s}") == f"clavicle_{s}"
        assert [parent(n) for n in (f"thigh_{s}", f"calf_{s}", f"foot_{s}", f"ball_{s}")] == \
            ["pelvis", f"thigh_{s}", f"calf_{s}", f"foot_{s}"]
    lower = [n.lower() for n in b.keys()]
    assert len(lower) == len(set(lower)), sorted(n for n in lower if lower.count(n) > 1)
    assert "neck" not in b and "Center" not in b


@pytest.mark.parametrize("bones", ["very_simple", "simple", "none"])
def test_vrchats_limb_bones_have_only_the_next_bone_as_a_child(ch, bones):
    """VRChat's IK reads the first child of the upper and lower arm and leg, and wants the neck and
    shoulders to be the chest's children."""
    export_prep.prep(ch, "vrc", bones, "later", log=lambda m: None)
    b = ch.armature.data.bones
    for side in ("Left", "Right"):
        for bone, child in (("arm", "elbow"), ("elbow", "wrist"), ("leg", "knee"), ("knee", "ankle")):
            assert [c.name for c in b[f"{side} {bone}"].children] == [f"{side} {child}"], (bones, side, bone)
        assert b[f"{side} shoulder"].parent.name == "Chest"
    assert b["Neck"].parent.name == "Chest" and b["Hips"].parent is None


def test_save_fbx_file_names_an_unreal_armature_armature(ch, tmp_path, monkeypatch):
    """Unreal makes the FBX's armature node an extra root bone unless it is called Armature."""
    tools = submodule("ui.tools")
    monkeypatch.setattr(tools, "open_folder", lambda folder: None)
    export_prep.prep(ch, "unreal", "very_simple", "later", log=lambda m: None)
    name = ch.armature.name
    path = tmp_path / "model.fbx"
    ch.collection.exporters[0].export_properties.filepath = str(path)
    bpy.context.view_layer.objects.active = ch.body
    assert bpy.ops.kkbp.save_fbx() == {"FINISHED"}
    fbx = path.read_bytes()
    assert b"Armature\x00\x01Model" in fbx and name.encode() not in fbx
    assert ch.armature.name == name  # its own name back
