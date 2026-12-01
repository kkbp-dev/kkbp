"""The torso's bones: the breasts and buttocks bones the handles move, the head's height and the
hips. In Edit Mode."""

from __future__ import annotations

import statistics

from .. import bones, meshes, names


def breasts_and_buttocks(build):
    """The breasts bone moves to the breasts' mean depth; a new Buttocks bone on the waist takes the
    two buttock bones, at their length and mean depth."""
    edit = build.metarig.data.edit_bones
    breasts = edit[names.BREASTS_BONE]
    left, right = edit[names.LEFT_BREAST_BONE1], edit[names.RIGHT_BREAST_BONE1]
    breasts.head.y = statistics.mean([left.head.y, right.head.y])
    breasts.tail.y = statistics.mean([left.tail.y, right.tail.y])

    buttocks = bones.copy_bone(build.metarig, names.WAIST_BONE, names.BUTTOCKS_BONE)
    buttocks.parent = edit[names.WAIST_BONE]
    left, right = edit[names.LEFT_BUTTOCK_BONE], edit[names.RIGHT_BUTTOCK_BONE]
    for side in (left, right):
        side.parent = buttocks
        side.length = buttocks.length
    buttocks.head.y = statistics.mean([left.head.y, right.head.y])
    buttocks.tail.y = statistics.mean([left.tail.y, right.tail.y])


def head_and_hips(build):
    """The head's tail at the top of the face: cf_J_FaceUp_ty's vertices, or with a head mod the first
    of cf_J_FaceBase, cf_J_FaceRoot and cf_s_head that weighs any (a head mod can skin its whole face
    to cf_J_FaceRoot). The hips start at the waist."""
    edit = build.metarig.data.edit_bones
    tops = ([names.ORIGINAL_FACE_BASE_DEFORM_BONE, names.ORIGINAL_FACE_ROOT_BONE, names.ORIGINAL_HEAD_DEFORM_BONE]
            if build.features.head_mod else [names.ORIGINAL_FACE_UP_DEFORM_BONE])
    top = next((t for t in tops if not meshes.is_group_empty(build.body, t)), tops[-1])
    edit[names.HEAD_BONE].tail.z = meshes.group_bounds(build.body, top).max_z
    edit[names.HIPS_BONE].head = edit[names.WAIST_BONE].head
