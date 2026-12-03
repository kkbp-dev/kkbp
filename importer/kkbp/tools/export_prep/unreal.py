"""Export prep for Unreal: the skeleton takes the Mannequin's shape and names, so Unreal's retargeting
recognises it: root > pelvis > spine_01..03 > neck_01 > head, the clavicles and arms off spine_03, and
pelvis > thigh > calf > foot > ball. The legs face one way so its IK works.

Unreal compares bone names without case, so the game's pelvis bone, which the readable names call
"Pelvis", can't stay beside the Mannequin's "pelvis" (the hips): it is merged into it, which also puts
the thighs straight under the pelvis. The lower shin bone between the calf and the foot is merged into
the calf, so the foot chain has no extra bone."""

from __future__ import annotations

from mathutils import Vector

from ...bone_names import EXACT_NAMES
from ...editing import editing
from .. import merge_weights
from . import common

# Bone Role -> the Mannequin's bone name.
MANNEQUIN = {
    "body_root": "root", "hips": "pelvis", "spine": "spine_01", "chest": "spine_02", "upper_chest": "spine_03",
    "neck": "neck_01", "head": "head",
    **{f"{side}_{part}": f"{name}_{s}" for side, s in (("left", "l"), ("right", "r")) for part, name in (
        ("shoulder", "clavicle"), ("upper_arm", "upperarm"), ("lower_arm", "lowerarm"), ("hand", "hand"),
        ("upper_leg", "thigh"), ("lower_leg", "calf"), ("foot", "foot"), ("toes", "ball"))},
}
# Merged into their parents: the game's pelvis (into the hips, Unreal's pelvis) and the lower shins (into
# the calves). No Bone Role marks them.
MERGED = (EXACT_NAMES["cf_j_waist01"], "cf_j_leg03_L", "cf_j_leg03_R")


def prepare(ch, skeleton, log):
    armature = ch.armature
    by_role = common.roles(skeleton)
    names = common.readable_names(armature, skeleton)
    names.update({by_role[r]: n for r, n in MANNEQUIN.items() if r in by_role})
    common.rename(armature, names)
    merge_weights.merge_weights(ch, armature, [n for n in MERGED if n in armature.data.bones])
    with editing(armature, "EDIT"):
        bones = armature.data.edit_bones
        for s in "lr":
            calf, ball = bones.get(f"calf_{s}"), bones.get(f"ball_{s}")
            if calf is not None:
                calf.tail.z = calf.head.z + 0.1
                calf.head.y += 0.01
            if ball is not None:
                ball.tail = ball.head + Vector((0.0, -0.05, 0.0))
