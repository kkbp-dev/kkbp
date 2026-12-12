"""The body board (ADR 0072): a small labelled panel beside the chest, following it, with up to two
sliders. "Shape without clothes" drives the Body Without Clothes key, the body as the game draws it
with every clothes slot off. "Show hidden skin" shows the skin the shown Outfit's alpha mask hides,
by taking the body material's Force visibility, and its outline's, from the game's value to 0 past
the slider's halfway point.

It is the face board's kind of panel (face/board.py): a frame that can't be selected, a label mesh
on a bone of its own, and sliders from 0 at their left to 1 at their right. All of it is in the NSFW
collection, so it shows with the NSFW bones. Each slider is there only when it has something to
drive: the key, found by its expression category, and a body material whose shader reads Force
visibility (Principled ignores the alpha mask, so it hides nothing). In SFW mode there is no board.
"""

from __future__ import annotations

from mathutils import Vector

from .... import templates
from ....character import ID, ROLE
from ....editing import editing
from ...outlines import OUTLINE
from .. import names
from .face import shapes
from .face.board import SLIDE, TEXT, FRAME_COLOR, LABEL_COLOR, Labels
from .face.terms import channel, driver

CATEGORY = "body"
CHEST = names.ORIGINAL_BONE_PREFIX + names.UPPER_CHEST_BONE
COLOR = (1.0, 0.45, 0.65)
LABEL = 0.058  # from a label's start to its slider
ROW = 0.0115  # from one slider to the next
REACH = 0.08  # how far above and below the chest bone's head Body's vertices count as the chest's
SHAPE_LABEL = "Shape without clothes"
SKIN_LABEL = "Show hidden skin"
SKIN_MATERIAL_ROLE = "body"
FORCE_VISIBILITY = "force_visibility"
SHOWN = 0  # the Force visibility that ignores the alpha mask


def build(build):
    rig, body, log, ctx = build.rig, build.body, build.log, build.ctx
    if body is None or (ctx.options.sfw_mode if "sfw_mode" in ctx.options else False):
        return
    keys = body.data.shape_keys
    targets = sorted({e.target for e in ctx.bundle.expressions.records if e.category == CATEGORY})
    targets = [t for t in targets if keys is not None and t in keys.key_blocks]
    skin = _skin_materials(build.character, body)
    rows = [(names.BOARD_CONTROL_PREFIX + t, SHAPE_LABEL if len(targets) == 1 else t) for t in targets]
    if skin:
        rows.append((names.BODY_SKIN_SLIDER, SKIN_LABEL))
    if not rows:
        return
    if CHEST not in rig.data.bones or names.NSFW_LAYER not in rig.data.collections_all:
        log.warning(f"The rig has no {CHEST} bone or {names.NSFW_LAYER} collection, so it has no body board")
        return
    chest = rig.data.bones[CHEST].head_local
    near = [v.co for v in body.data.vertices if abs(v.co.z - chest.z) < REACH]
    side = max((co.x for co in near), default=chest.x + 0.15)
    front = min((co.y for co in near), default=chest.y - 0.1)

    width = LABEL + SLIDE + 0.014
    height = 0.02 + len(rows) * ROW
    x0, y, z0 = side + 0.06, front - 0.01, chest.z
    sliders = []
    with editing(rig, "EDIT"):
        edit = rig.data.edit_bones
        shapes.new_bone(edit, names.BODY_BOARD_BONE, (x0, y, z0), parent=CHEST, length=0.02)
        shapes.new_bone(edit, names.BODY_BOARD_LABELS_BONE, (x0, y, z0), parent=names.BODY_BOARD_BONE, length=0.02)
        for i, (name, label) in enumerate(rows):
            at = Vector((x0 + 0.006 + LABEL, y - 0.001, z0 + height - 0.018 - i * ROW))
            shapes.new_bone(edit, name, at, parent=names.BODY_BOARD_BONE, length=0.006)
            sliders.append((name, label, at))
    for bone in (names.BODY_BOARD_BONE, names.BODY_BOARD_LABELS_BONE):
        rig.data.bones[bone].hide_select = True  # scenery: only the sliders move
        shapes.lock(rig.pose.bones[bone])
        shapes.put(rig, bone, names.NSFW_LAYER)

    rest = rig.data.bones[names.BODY_BOARD_BONE].matrix_local.inverted()
    frame = [shapes.rect(-0.002, -0.002, width, height)]
    labels = Labels()
    for name, label, at in sliders:
        local = rest @ at
        frame.append(([(local.x, local.y), (local.x + SLIDE, local.y), (local.x, local.y - 0.002),
                       (local.x, local.y + 0.002), (local.x + SLIDE, local.y - 0.002),
                       (local.x + SLIDE, local.y + 0.002)], [(0, 1), (2, 3), (4, 5)]))
        pose_bone = rig.pose.bones[name]
        shapes.put(rig, name, names.NSFW_LAYER)
        shapes.lock(pose_bone, location=(False, True, True))
        shapes.limit_location(pose_bone, x=(0.0, SLIDE))
        shapes.widget(build, rig, name, shapes.rect(-0.0022, -0.0038, 0.0022, 0.0038), color=COLOR)
        labels.add(label, at + Vector((-LABEL + 0.002, -0.0005, 0.0)), size=TEXT)
    k = round(1 / SLIDE, 4)
    for name, target in zip((r[0] for r in rows), targets):
        driver(keys, f'key_blocks["{target}"].value', f"clamp(x*{k},0,1)", [("x", channel(rig, name, "LOC_X"))])
        keys.key_blocks[target].slider_max = 1.0
    driven = []
    for mat in skin:
        _drive_skin(build.character, rig, mat, round(SLIDE / 2, 6))
        driven.append(mat.name)
    labels.add("BODY", Vector((x0 + width - 0.004, y - 0.0015, z0 + height + 0.007)), size=0.0072, align="RIGHT")
    shapes.widget(build, rig, names.BODY_BOARD_BONE, shapes.combine(*frame), color=FRAME_COLOR, wire=1.0)
    shapes.mesh_widget(build, rig, names.BODY_BOARD_LABELS_BONE,
                       labels.mesh(rig.data.bones[names.BODY_BOARD_LABELS_BONE].matrix_local.inverted()),
                       color=LABEL_COLOR, wire=1.0)
    shapes.hang_from_pivots(rig, [names.BODY_BOARD_LABELS_BONE] + [s[0] for s in sliders])
    shown = targets + ([f"Force visibility of {', '.join(driven)}"] if driven else [])
    log.info(f"The body board drives {', '.join(shown)}, in the {names.NSFW_LAYER} collection")


def _skin_materials(ch, body):
    """Body's skin materials whose shader reads Force visibility, then the outlines made from them."""
    skin = []
    for slot in body.material_slots:
        mat = slot.material
        if mat is not None and mat.get(ROLE) == SKIN_MATERIAL_ROLE and mat not in skin and _reads(mat):
            skin.append(mat)
    ids = {m.get(ID) for m in skin}
    outlines = [s.material for s in body.material_slots
                if s.material is not None and s.material.get(OUTLINE) in ids and _reads(s.material)]
    return skin + [m for m in dict.fromkeys(outlines)]


def _reads(mat) -> bool:
    """Whether the material's shader group uses its Force visibility input."""
    if FORCE_VISIBILITY not in templates.params(mat):
        return False
    socket = templates.param(mat, FORCE_VISIBILITY)
    group = getattr(socket.node, "node_tree", None)
    if socket.is_output or group is None:
        return False
    return any(link.from_node.type == "GROUP_INPUT" and link.from_socket.name == socket.name
               for link in group.links)


def _drive_skin(ch, rig, mat, half):
    """The material reads its Force visibility from each object it is drawn on (`read_from_objects`:
    a driver on the material would re-evaluate it every frame the slider is animated); there it is
    the game's value until the slider passes `half`, and SHOWN from there."""
    game = int(templates.param(mat, FORCE_VISIBILITY).default_value)
    prop = templates.read_from_objects(mat, FORCE_VISIBILITY)
    slider = channel(rig, names.BODY_SKIN_SLIDER, "LOC_X")
    for obj in ch.parts():
        if obj.type == "MESH" and any(s.material == mat for s in obj.material_slots):
            obj[prop] = float(game)
            driver(obj, f'["{prop}"]', f"{SHOWN}+({game - SHOWN})*(x<{half})", [("x", slider)])
