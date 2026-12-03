"""The atlas, in Blender, made on the Character itself (ADR 0063): its meshes use one atlas per
texture kind (light, dark, normal; with "all_textures" the detail, alpha and colour masks too), or
several where one would be over the size limit. The layout, the UV maths and the painting are
kkbp/atlas, which has no bpy; this module reads the images, applies the UVs and makes the atlas
materials.

One atlas is made per Outfit and Part type: the body alone, each Outfit's clothes, each Outfit's
alternates and each Outfit's hair, whether they are one object or several (Separate Clothing). Every
other Part gets its own. With "none" there is no atlas: each material gets a plain material of its
own, from its own pictures, with its UVs as they were; the KK materials are kept, so an atlas can
still be made of them (`restore`).

An atlas material is a plain Principled BSDF with the light atlas as its colour and alpha and the
normal atlas as its normal map (ADR 0050): Blender's FBX exporter only finds the textures
of such a material, and embeds them. The other atlases are files in the folder only. The materials
of one atlas with the same render method become one material.

The body's alpha mask hides the skin under the shown Outfit's clothes (ADR 0055). `body_mask` folds
in the shown Outfit's ("shown"), none ("none"), or the shown Outfit's and, saved beside it, a light
atlas with each Outfit's ("every")."""

from __future__ import annotations

import io
from pathlib import Path

import bpy

from ... import templates
from ...character import ID, KEY, OUTFIT, ROLE
from ...outfit_textures import TEXTURES
from .common import OUTLINE, tidy_slots

# The texture slots each atlas mode makes an atlas of.
WITHOUT_EYESHADOW = {"main.light": "main.light_no_eyeshadow", "main.dark": "main.dark_no_eyeshadow"}
SLOTS = {"atlas": ("main.light", "main.dark", "normal"),
         "skip_eyes": ("main.light", "main.dark", "normal"),
         "none": ("main.light", "main.dark", "normal"),
         "all_textures": ("main.light", "main.dark", "normal", "detail_normal", "alpha_mask", "color_mask",
                          "detail_mask")}
EYES = ("eye_l", "eye_r")  # "skip_eyes" leaves these with their own textures, so the eyes can still move
UV_MAP = "uv_main"
# The slots an atlas material shows, and so the only atlases loaded into Blender.
SHOWN = ("main.light", "normal")
NORMALS = ("normal", "detail_normal")
FLAT_NORMAL = (128, 128, 255, 255)  # what a material without a normal map gets in a normal atlas
ATLAS_OF = "kkbp_atlas_of"  # on an atlas material: the bundle Ids of the materials it stands in for, one a line
# The Part Roles whose Parts share an atlas per Outfit, and what the atlas is called when they are several.
BY_OUTFIT = {"outfit": "Outfit", "alt_outfit": "Alts", "hair": "Hair"}
MASK = "alpha_mask"  # the slot of the Body Textures' mask that hides the skin under the clothes


def build(ch, mode: str, folder: Path, log, max_side: int | None = None, body_mask: str = "shown"):
    """Makes the Character's materials for export, in place: atlases, or with "none" a plain material
    each. An atlas wider than `max_side` pixels is split into several.
    Pillow is required to import, so it is there; it is imported here, not when the add-on loads,
    because the add-on must load without it to offer installing it."""
    folder.mkdir(parents=True, exist_ok=True)
    meshes = [o for o in ch.parts() if o.type == "MESH" and o.get(ROLE) != "low_poly"]
    if mode == "skip_eyes":
        for obj in meshes:
            _simple_eyes(obj)
    if mode == "none":
        _plain(ch, meshes, folder, log, body_mask)
        return
    groups = {}  # key -> (label, [object, ...], [material, ...])
    for obj in meshes:
        if not obj.data.uv_layers:
            log(f"{obj.name} has no UV map, so its materials are left as they are")
            continue
        for mat in _atlased(obj):
            _, objects, materials = groups.setdefault(_group_key(obj), (None, [], []))
            if obj not in objects:
                objects.append(obj)
            if mat not in materials:
                materials.append(mat)
    for key, (_, objects, materials) in groups.items():
        _atlas_group(ch, _label(key, objects), objects, materials, mode, folder, log, max_side, body_mask)
    for obj in meshes:
        tidy_slots(obj)
    for mat in [m for m in ch.materials() if m.use_fake_user]:
        mat.use_fake_user = False  # kept by "none" for this; the atlas can't be undone but with Ctrl+Z


def restore(ch) -> int:
    """Puts back the KK materials that "none" made plain, so an atlas can be made of them. Returns how
    many slots it changed."""
    changed = 0
    for obj in [o for o in ch.parts() if o.type == "MESH"]:
        for slot in obj.material_slots:
            ids = sources(slot.material) if slot.material is not None and slot.material.get(ATLAS_OF) else []
            original = ch.material(ids[0]) if len(ids) == 1 else None
            if original is not None and original.get(templates.TEMPLATE):
                slot.material = original
                changed += 1
    return changed


def _plain(ch, meshes, folder, log, body_mask):
    """"none": each material gets a plain material showing its own light picture, with its alpha mask
    folded in, and its normal map; the UVs stay as they are. The KK material is kept (a fake user),
    so Make Atlas can put it back and make an atlas after all."""
    done = {}
    for obj in meshes:
        for mat in _atlased(obj):
            if mat in done:
                continue
            masked = _mask_materials([mat])
            alpha = {mat.name: _pil(_image(mat, MASK))} if body_mask != "none" or mat not in masked else {}
            label = _safe(mat.name)
            images = {}
            for slot in SLOTS["none"]:
                picture = _pictures([mat], slot, alpha)[mat.name]
                if isinstance(picture, tuple):
                    continue
                path = folder / f"{label} {slot}.png"
                picture.save(path)
                if slot in SHOWN:
                    images[slot] = _load(ch, path, slot)
            if body_mask == "every":
                _every_outfit(None, [mat], masked, alpha, folder, label)
            mat.use_fake_user = True
            done[mat] = _simple_material(f"{label} Simple", images, [mat])
    for obj in meshes:
        for slot in obj.material_slots:
            if slot.material in done:
                slot.material = done[slot.material]
        tidy_slots(obj)
    log(f"{len(done)} materials made plain, each with its own pictures")


def _load(ch, path, slot):
    image = bpy.data.images.load(str(path), check_existing=False)
    if slot in NORMALS:
        image.colorspace_settings.name = "Non-Color"  # a Normal Map node reads the values as they are
    image.pack()
    image[KEY] = ch.key
    return image


def sources(material) -> list[str]:
    """The bundle Ids of the Character's materials an atlas material stands in for."""
    return material.get(ATLAS_OF, "").split("\n")


def _atlased(obj) -> list:
    """The object's materials an atlas takes: those with a light texture."""
    materials = [s.material for s in obj.material_slots
                 if s.material is not None and s.material.get(templates.TEMPLATE) and not s.material.get(OUTLINE)
                 and "main.light" in templates.template_of(s.material).textures]
    return [m for m in dict.fromkeys(materials) if _image(m, "main.light") is not None]


def _group_key(obj):
    role = obj.get(ROLE)
    if role in BY_OUTFIT and obj.get(OUTFIT) is not None:
        return (role, obj[OUTFIT])
    return ("object", obj.name)


def _label(key, objects) -> str:
    if isinstance(key, bpy.types.Material):
        return _safe(key.name)
    if len(objects) == 1:
        return _safe(objects[0].name)
    role, outfit = key
    return f"{BY_OUTFIT[role]} {outfit:02d}"


def _simple_eyes(obj):
    """"Atlas without the eyes": each eye gets a plain material with its own light texture, which the
    FBX exporter reads too."""
    for slot in obj.material_slots:
        mat = slot.material
        if mat is not None and mat.get(ROLE) in EYES and mat.get(templates.TEMPLATE) and _image(mat, "main.light"):
            slot.material = _simple_material(f"{mat.name} Simple", {"main.light": _image(mat, "main.light")}, [mat])


def _mask_materials(materials) -> set:
    """The materials whose alpha mask is the Body Textures' one, which follows the shown Outfit: those
    that store each Outfit's, or with one Outfit, the body's."""
    stored = {m for m in materials if MASK in (m.get(TEXTURES) or {}).get("slots", {})}
    return stored or {m for m in materials if m.get(ROLE) == "body"}


def _outfit_masks(mat) -> dict[int, object]:
    """Outfit -> the alpha mask image it puts in `mat`, for a material that stores them."""
    by_outfit = (mat.get(TEXTURES) or {}).get("slots", {}).get(MASK, {})
    return {int(n): entry.get("image") for n, entry in by_outfit.items()}


def _pictures(group, slot, alpha):
    """The pictures for one atlas of `slot`, with `alpha` (material name -> mask picture) folded into
    the light and dark ones."""
    from ... import atlas

    pictures = {}
    for mat in group:
        image = _image(mat, slot)
        picture = _pil(image) if image is not None else None
        if picture is not None and slot in ("main.light", "main.dark") and alpha.get(mat.name) is not None \
                and _keeps_alpha(mat):
            inverted = templates.template_of(mat).inverted_masks is not None
            picture = atlas.apply_alpha_mask(picture, alpha[mat.name], inverted)
        blank = FLAT_NORMAL if slot in NORMALS else (0, 0, 0, 0)
        pictures[mat.name] = picture if picture is not None else blank
    return pictures


def _atlas_group(ch, label, objects, materials, mode, folder, log, max_side, body_mask):
    from ... import atlas

    loops = {(obj, m): [] for obj in objects for m in materials}
    for obj in objects:
        for poly in obj.data.polygons:
            mat = obj.material_slots[poly.material_index].material
            if (obj, mat) in loops:
                loops[(obj, mat)].extend(poly.loop_indices)
    uvs = {obj: obj.data.uv_layers.get(UV_MAP) or obj.data.uv_layers.active for obj in objects}
    pieces = []
    for mat in materials:
        coords = [uvs[obj].data[i].uv for obj in objects for i in loops[(obj, mat)]]
        max_uv = (max((c.x for c in coords), default=1.0), max((c.y for c in coords), default=1.0))
        pieces.append(atlas.Piece(mat.name, tuple(_image(mat, "main.light").size), max_uv))
    layouts = atlas.plan_split(pieces, max_side=max_side)
    masked = _mask_materials(materials)
    alpha = {m.name: _pil(_image(m, MASK)) for m in materials if body_mask != "none" or m not in masked}
    for number, layout in enumerate(layouts, 1):
        group = [m for m in materials if m.name in layout.pieces]
        name = f"{label} {number}" if len(layouts) > 1 else label
        atlas_images = {}
        for slot in SLOTS[mode]:
            pictures = _pictures(group, slot, alpha)
            if all(isinstance(p, tuple) for p in pictures.values()):
                continue
            path = folder / f"{name} {slot}.png"
            atlas.compose(layout, pictures).save(path)
            if slot in SHOWN:
                atlas_images[slot] = _load(ch, path, slot)
        if body_mask == "every":
            _every_outfit(layout, group, masked, alpha, folder, name)
        for obj in objects:
            uv = uvs[obj]
            for mat in group:
                for i in loops[(obj, mat)]:
                    u, v = uv.data[i].uv
                    uv.data[i].uv = atlas.remap(layout, mat.name, u, v)
        # One material per render method: the materials of one atlas differ in nothing else.
        merged = {}
        for method in dict.fromkeys(m.surface_render_method for m in group):
            title = f"{name} Atlas" + (" Blended" if method == "BLENDED" else "")
            merged[method] = _simple_material(title, atlas_images, [m for m in group if m.surface_render_method == method])
        for obj in objects:
            for slot in obj.material_slots:
                if slot.material in group:
                    slot.material = merged[slot.material.surface_render_method]
    sizes = ", ".join(f"{l.size[0]} x {l.size[1]}" for l in layouts)
    if len(layouts) == 1:
        log(f"{label}: {len(materials)} materials in one atlas of {sizes}")
    else:
        log(f"{label}: {len(materials)} materials in {len(layouts)} atlases ({sizes}), split to stay within "
            f"{max_side} px")
    for layout in layouts:
        if max_side is not None and layout.size[0] > max_side:
            log(f"{label}: {next(iter(layout.pieces))} alone is {layout.size[0]} px, over the {max_side} px "
                f"limit; it isn't scaled down, so its atlas is that size")


def _every_outfit(layout, group, masked, alpha, folder, name):
    """With "every": a light atlas (or with no `layout`, the one material's light picture) for each Outfit, with that Outfit's alpha mask in the body's
    materials, saved as `<name> main.light (Outfit NN).png` to swap in another program."""
    from ... import atlas

    stored = {m: _outfit_masks(m) for m in group if m in masked}
    outfits = sorted({n for masks in stored.values() for n in masks})
    if len(outfits) < 2:
        return
    for outfit in outfits:
        own = dict(alpha)
        for mat, masks in stored.items():
            own[mat.name] = _pil(masks.get(outfit))
        pictures = _pictures(group, "main.light", own)
        picture = atlas.compose(layout, pictures) if layout is not None else pictures[group[0].name]
        picture.save(folder / f"{name} main.light (Outfit {outfit:02d}).png")


def _simple_material(name, images, originals):
    """A Principled BSDF material standing in for `originals`, which share a render method:
    `images["main.light"]` is its colour and alpha, `images["normal"]` its normal map. Blender's FBX
    exporter reads textures only from a Principled BSDF in the material's own tree, wired to the
    output (ADR 0050)."""
    simple = bpy.data.materials.new(name)
    simple[ATLAS_OF] = "\n".join(m.get(ID, m.name) for m in originals)
    simple.surface_render_method = originals[0].surface_render_method
    if simple.node_tree is None:
        simple.use_nodes = True
    tree = simple.node_tree
    tree.nodes.clear()
    output = tree.nodes.new("ShaderNodeOutputMaterial")
    output.location = (300, 0)
    bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 1.0  # matte: the colours are the bake's, not a lit surface's
    bsdf.inputs["Specular IOR Level"].default_value = 0.0
    tree.links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
    light = images.get("main.light")
    if light is not None:
        node = _image_node(tree, "main.light", light, (-400, 150))
        tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
        tree.links.new(node.outputs["Alpha"], bsdf.inputs["Alpha"])
    normal = images.get("normal")
    if normal is not None:
        node = _image_node(tree, "normal", normal, (-650, -250))
        normal_map = tree.nodes.new("ShaderNodeNormalMap")
        normal_map.location = (-300, -250)
        normal_map.uv_map = UV_MAP
        tree.links.new(node.outputs["Color"], normal_map.inputs["Color"])
        tree.links.new(normal_map.outputs["Normal"], bsdf.inputs["Normal"])
    return simple


def _image_node(tree, slot, image, location):
    node = tree.nodes.new("ShaderNodeTexImage")
    node.name = node.label = f"tex.{slot}"
    node.image = image
    node.location = location
    return node


def shown(mat, slot):
    """The image an atlas material shows for `slot` ("main.light" or "normal"), or None."""
    node = mat.node_tree.nodes.get(f"tex.{slot}")
    return node.image if node is not None else None


def _keeps_alpha(mat):
    """The legacy prep left materials whose shader forces them visible (force_visibility 0) alone."""
    try:
        return templates.param(mat, "force_visibility").default_value != 0
    except templates.TemplateError:
        return True


def _image(mat, slot):
    """The material's image for `slot`. A face whose Eyeshadow is below a half gives its bakes without
    eyeshadow as its light and dark (ADR 0046): an atlas holds one of the two."""
    plain = WITHOUT_EYESHADOW.get(slot)
    if plain is not None and "eyeshadow" in templates.params(mat) and templates.param(mat, "eyeshadow").default_value < 0.5:
        slot = plain
    node = templates.texture_node(mat, slot)
    return node.image if node is not None and node.image is not None and node.image.size[0] else None


def _pil(image):
    from PIL import Image

    if image is None:
        return None
    if image.packed_file is not None:
        return Image.open(io.BytesIO(image.packed_file.data)).convert("RGBA")
    path = bpy.path.abspath(image.filepath)
    return Image.open(path).convert("RGBA") if path and Path(path).is_file() else None


def _safe(name):
    return "".join(c for c in name if c not in '\\`*<>.:?|/"')
