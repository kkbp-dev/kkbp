"""Export prep for VRChat: as VRM, with the upper chest merged too, so the neck and shoulders are the
chest's own children, as VRChat's rig requirements ask. VRChat's IK also reads only the first child of
the upper and lower arm and leg, so every other bone on them (the game's twist and correction bones,
which another program can't drive) is merged into them, whatever the Bones choice."""

from __future__ import annotations

from .. import merge_weights
from . import common, vrm

LIMBS = tuple(f"{side}_{part}" for side in ("left", "right")
              for part in ("upper_arm", "lower_arm", "upper_leg", "lower_leg"))


def prepare(ch, skeleton, log):
    upper_chest = skeleton.by_role("upper_chest")
    vrm.prepare(ch, skeleton, log, extra_merged=("Upper Chest",) if upper_chest else ())
    merged = merge_weights.merge_weights(ch, ch.armature, limb_extras(ch.armature, skeleton))
    if merged:
        log(f"Merged {merged} twist and correction bones on the arms and legs, for VRChat's IK")


def limb_extras(armature, skeleton) -> list[str]:
    """The bones under the arms and legs that aren't the next bone of the limb: each child of a limb
    bone without a Bone Role, with everything under it, unless a bone with a Bone Role is among them."""
    by_role = common.roles(skeleton)
    names = common.readable_names(armature, skeleton)
    roled = {names.get(i, i) for i in by_role.values()}
    out = []
    for role in LIMBS:
        bone = armature.data.bones.get(names.get(by_role.get(role), ""))
        if bone is None:
            continue
        for child in bone.children:
            subtree = [child] + list(child.children_recursive)
            if child.name not in roled and not any(b.name in roled for b in subtree):
                out += [b.name for b in subtree]
    return out
