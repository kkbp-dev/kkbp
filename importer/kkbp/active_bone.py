"""Keeps a Character's rig's active bone visible when its bone collection is hidden (issue #16).

Hiding a bone collection that holds the active bone hides that bone, so the sidebar's Transform
panel disappears in the same click. When Rig Layers sits under it, the panel moves up under the
pressed button, Blender misses the mouse release, and it stays in drag-toggle mode until the next
click: moving the mouse toggles other layers. So when a layer is hidden with the active bone in it,
the next visible bone in the rig's order becomes active and selected instead, and the Transform
panel stays.

Blender's message bus reports the change from the UI and from Python alike; loading a file clears
it, so it is subscribed again after each load.
"""

import bpy

from .character import ROLE

_OWNER = object()  # the message bus subscription's owner


def register():
    _subscribe()
    if _after_load not in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.append(_after_load)


def unregister():
    if _after_load in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.remove(_after_load)
    bpy.msgbus.clear_by_owner(_OWNER)


def keep_visible():
    """For each Character's rig (Part Role `rig`) whose active bone is now hidden, makes the next
    visible bone active and selected. A rig with no visible bone, or one this file can't change
    (linked), is left alone."""
    for rig in [o for o in bpy.data.objects if o.type == "ARMATURE" and o.get(ROLE) == "rig"]:
        active = rig.data.bones.active
        if active is None or _visible(active) or rig.data.library is not None:
            continue
        bones = list(rig.data.bones)
        start = bones.index(active)
        following = next((b for b in bones[start + 1:] + bones[:start] if _visible(b)), None)
        if following is None:
            continue
        old = rig.pose.bones.get(active.name)
        if old is not None:
            old.select = False
        rig.data.bones.active = following
        rig.pose.bones[following.name].select = True


def _visible(bone) -> bool:
    """Whether `bone` shows: not hidden, and in a visible bone collection (or in none)."""
    return not bone.hide and (not bone.collections or any(c.is_visible_effectively for c in bone.collections))


def _subscribe():
    bpy.msgbus.clear_by_owner(_OWNER)
    bpy.msgbus.subscribe_rna(key=(bpy.types.BoneCollection, "is_visible"), owner=_OWNER, args=(),
                             notify=keep_visible)


@bpy.app.handlers.persistent
def _after_load(*_):
    """Loading a file clears the message bus."""
    _subscribe()
