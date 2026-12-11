"""A Character's Collection linked into a file is made a library override, fully editable, as
Library Override > Make > Selected & Content would (ADR 0071).

Blender calls `blend_import_pre` and `blend_import_post` around every link and append, the Asset
Browser's drops and File > Link among them. The post handler runs inside the operator that linked,
and a drop makes its instance empty only after it, so the override is made a moment later, from a
timer. What the import placed in a scene is told apart from what was there by comparing with what
`blend_import_pre` saw: an instance empty that wasn't there, or the linked Collection put in a
scene's Collections. Linking from Python (`bpy.data.libraries.load`) places nothing and passes none
of the options the UI's link passes, so a script that links a Character keeps it as it is.

The override goes where the instance empty was, and the empty is removed, as after a drop.
"""

from __future__ import annotations

import bpy
from mathutils import Matrix

from . import compat, settings
from .character import KEY, SUB_COLLECTION

# The options the UI's link passes and Python's `bpy.data.libraries.load` doesn't: the import puts
# what it links into the scene.
_PLACING = {"USE_ACTIVE_COLLECTION", "COLLECTION_INSTANCE"}
UNDO_MESSAGE = "Override linked Character"

# What blend_import_pre saw, until the timer has used it: {scene name: (instance empty names,
# linked Collections in the scene as (name, library path))}. None while nothing is recorded.
_before: dict[str, tuple[set[str], set[tuple[str, str]]]] | None = None
# The linked Character Collections the imports since then brought in, as (name, library path).
_pending: set[tuple[str, str]] = set()


def register():
    for handlers, handler in _HANDLERS:
        if handler not in handlers:
            handlers.append(handler)


def unregister():
    global _before
    for handlers, handler in _HANDLERS:
        if handler in handlers:
            handlers.remove(handler)
    if bpy.app.timers.is_registered(override_pending):
        bpy.app.timers.unregister(override_pending)
    _before = None
    _pending.clear()


def is_character(collection) -> bool:
    """Whether `collection` is a Character's own Collection, linked and not an override."""
    return (collection.library is not None and collection.override_library is None
            and isinstance(collection.get(KEY), str) and SUB_COLLECTION not in collection)


@bpy.app.handlers.persistent
def _before_import(context):
    global _before
    if _before is not None or not settings.override_linked_characters():
        return  # an import before the timer has run keeps the first one's state
    _before = {scene.name: (set(_instance_empties(scene)), set(_linked_in(scene))) for scene in bpy.data.scenes}


@bpy.app.handlers.persistent
def _after_import(context):
    global _before
    if _before is None:
        return
    options = set(context.options)
    if "LINK" in options and options & _PLACING:
        _pending.update(_ref(i.id) for i in context.import_items
                        if i.id_type == "COLLECTION" and i.id is not None and is_character(i.id))
    if not _pending:
        _before = None
    elif not bpy.app.timers.is_registered(override_pending):
        bpy.app.timers.register(override_pending, first_interval=0.0)


def override_pending():
    """Overrides every linked Character Collection the last imports placed in a scene. Run by a
    timer after the import; the tests call it themselves."""
    global _before
    before, pending = _before or {}, set(_pending)
    _before = None
    _pending.clear()
    made = 0
    for scene in bpy.data.scenes:
        empties_before, linked_before = before.get(scene.name, (set(), set()))
        view_layer = _view_layer(scene)
        for name in _instance_empties(scene):
            empty = bpy.data.objects.get(name)
            if name in empties_before or empty is None or _ref(empty.instance_collection) not in pending:
                continue
            made += _override_instance(scene, view_layer, empty)
        for ref in _linked_in(scene):
            if ref in pending and ref not in linked_before:
                made += _override_placed(scene, view_layer, bpy.data.collections.get(ref))
    if made:
        compat.undo_push(UNDO_MESSAGE)
    return None  # once


def _override_instance(scene, view_layer, empty) -> int:
    """Overrides the Collection `empty` instances, puts it where the empty showed it and removes
    the empty."""
    linked = empty.instance_collection
    placed = empty.matrix_world @ Matrix.Translation(-linked.instance_offset)
    override = linked.override_hierarchy_create(scene, view_layer, reference=empty, do_fully_editable=True)
    if override is None:
        return 0
    for obj in [o for o in override.all_objects if o.parent is None and o.library is None]:
        obj.matrix_world = placed @ obj.matrix_world
    bpy.data.objects.remove(empty)
    return 1


def _override_placed(scene, view_layer, linked) -> int:
    """Overrides a linked Collection the import put straight into the scene's Collections (Link
    with Instance switched off). The override goes where it was, and the linked one leaves the
    scene."""
    if linked is None:
        return 0
    parents = [c for c in [scene.collection, *scene.collection.children_recursive]
               if any(child == linked for child in c.children)]
    override = linked.override_hierarchy_create(scene, view_layer, do_fully_editable=True)
    if override is None:
        return 0
    for parent in parents:
        if not any(child == override for child in parent.children):
            parent.children.link(override)
        parent.children.unlink(linked)
    return 1


def _instance_empties(scene):
    """The names of `scene`'s local objects that instance a linked Collection."""
    return [o.name for o in scene.objects if o.library is None and o.instance_type == "COLLECTION"
            and o.instance_collection is not None and o.instance_collection.library is not None]


def _linked_in(scene):
    """The linked Collections among `scene`'s Collections, as (name, library path)."""
    return [_ref(c) for c in scene.collection.children_recursive if c.library is not None]


def _ref(collection) -> tuple[str, str] | None:
    """A Collection's name and library path: what finds it again after undo invalidates it."""
    if collection is None:
        return None
    return collection.name, collection.library.filepath if collection.library else ""


def _view_layer(scene):
    current = bpy.context.view_layer
    if current is not None and bpy.context.scene == scene:
        return current
    return scene.view_layers[0]


_HANDLERS = ((bpy.app.handlers.blend_import_pre, _before_import),
             (bpy.app.handlers.blend_import_post, _after_import))
