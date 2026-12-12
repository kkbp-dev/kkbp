"""The body board (ADR 0072): a small labelled panel beside the chest, following it, with one slider
for the Body Without Clothes key, the body as the game draws it with every clothes slot off.

It is the face board's kind of panel (face/board.py): a frame that can't be selected, a label mesh
on a bone of its own, and a slider that drives the key from 0 at its left to 1 at its right. All of
it is in the NSFW collection, so it shows with the NSFW bones. It is made only when Body has the
key, found by its expression category.
"""

from __future__ import annotations

from mathutils import Vector

from ....editing import editing
from .. import names
from .face import shapes
from .face.board import SLIDE, TEXT, FRAME_COLOR, LABEL_COLOR, Labels
from .face.terms import channel, driver

CATEGORY = "body"
CHEST = names.ORIGINAL_BONE_PREFIX + names.UPPER_CHEST_BONE
COLOR = (1.0, 0.45, 0.65)
LABEL = 0.056  # from a label's start to its slider
REACH = 0.08  # how far above and below the chest bone's head Body's vertices count as the chest's
LABEL_TEXT = "Without clothes"


def build(build):
    rig, body, log = build.rig, build.body, build.log
    keys = body.data.shape_keys if body is not None else None
    targets = sorted({e.target for e in build.ctx.bundle.expressions.records if e.category == CATEGORY})
    targets = [t for t in targets if keys is not None and t in keys.key_blocks]
    if not targets:
        return
    if CHEST not in rig.data.bones or names.NSFW_LAYER not in rig.data.collections_all:
        log.warning(f"The rig has no {CHEST} bone or {names.NSFW_LAYER} collection, so it has no body board")
        return
    chest = rig.data.bones[CHEST].head_local
    near = [v.co for v in body.data.vertices if abs(v.co.z - chest.z) < REACH]
    side = max((co.x for co in near), default=chest.x + 0.15)
    front = min((co.y for co in near), default=chest.y - 0.1)

    rows = len(targets)
    width = LABEL + SLIDE + 0.014
    height = 0.02 + rows * 0.0115
    x0, y, z0 = side + 0.06, front - 0.01, chest.z
    sliders = []
    with editing(rig, "EDIT"):
        edit = rig.data.edit_bones
        shapes.new_bone(edit, names.BODY_BOARD_BONE, (x0, y, z0), parent=CHEST, length=0.02)
        shapes.new_bone(edit, names.BODY_BOARD_LABELS_BONE, (x0, y, z0), parent=names.BODY_BOARD_BONE, length=0.02)
        for i, target in enumerate(targets):
            at = Vector((x0 + 0.006 + LABEL, y - 0.001, z0 + height - 0.018 - i * 0.0115))
            name = names.BOARD_CONTROL_PREFIX + target
            shapes.new_bone(edit, name, at, parent=names.BODY_BOARD_BONE, length=0.006)
            sliders.append((name, target, at))
    for bone in (names.BODY_BOARD_BONE, names.BODY_BOARD_LABELS_BONE):
        rig.data.bones[bone].hide_select = True  # scenery: only the sliders move
        shapes.lock(rig.pose.bones[bone])
        shapes.put(rig, bone, names.NSFW_LAYER)

    rest = rig.data.bones[names.BODY_BOARD_BONE].matrix_local.inverted()
    frame = [shapes.rect(-0.002, -0.002, width, height)]
    labels = Labels()
    for name, target, at in sliders:
        local = rest @ at
        frame.append(([(local.x, local.y), (local.x + SLIDE, local.y), (local.x, local.y - 0.002),
                       (local.x, local.y + 0.002), (local.x + SLIDE, local.y - 0.002),
                       (local.x + SLIDE, local.y + 0.002)], [(0, 1), (2, 3), (4, 5)]))
        pose_bone = rig.pose.bones[name]
        shapes.put(rig, name, names.NSFW_LAYER)
        shapes.lock(pose_bone, location=(False, True, True))
        shapes.limit_location(pose_bone, x=(0.0, SLIDE))
        shapes.widget(build, rig, name, shapes.rect(-0.0022, -0.0038, 0.0022, 0.0038), color=COLOR)
        labels.add(LABEL_TEXT if len(targets) == 1 else target, at + Vector((-LABEL + 0.002, -0.0005, 0.0)), size=TEXT)
        k = round(1 / SLIDE, 4)
        driver(keys, f'key_blocks["{target}"].value', f"clamp(x*{k},0,1)", [("x", channel(rig, name, "LOC_X"))])
        keys.key_blocks[target].slider_max = 1.0
    labels.add("BODY", Vector((x0 + width - 0.004, y - 0.0015, z0 + height + 0.007)), size=0.0072, align="RIGHT")
    shapes.widget(build, rig, names.BODY_BOARD_BONE, shapes.combine(*frame), color=FRAME_COLOR, wire=1.0)
    shapes.mesh_widget(build, rig, names.BODY_BOARD_LABELS_BONE,
                       labels.mesh(rig.data.bones[names.BODY_BOARD_LABELS_BONE].matrix_local.inverted()),
                       color=LABEL_COLOR, wire=1.0)
    shapes.hang_from_pivots(rig, [names.BODY_BOARD_LABELS_BONE] + [s[0] for s in sliders])
    log.info(f"The body board drives {', '.join(targets)}, in the {names.NSFW_LAYER} collection")

