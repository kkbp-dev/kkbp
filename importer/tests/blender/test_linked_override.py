"""A Character's Collection linked into a file becomes a fully editable library override (ADR 0071).

Timers don't run while the tests do, so each test runs the step the import's timer would."""

import bpy
import pytest

from conftest import submodule

character = submodule("character")
linked_override = submodule("linked_override")
settings = submodule("settings")
Character = character.Character

CURSOR = (2.0, 1.0, 0.0)


@pytest.fixture(autouse=True)
def switched_on():
    prefs = settings.preferences()
    before = prefs.override_linked_characters
    prefs.override_linked_characters = True
    yield prefs
    prefs.override_linked_characters = before
    if bpy.app.timers.is_registered(linked_override.override_pending):
        bpy.app.timers.unregister(linked_override.override_pending)
    linked_override.override_pending()  # forgets anything a test left


def _saved_character(tmp_path):
    """Chika with a rig and a Body parented to it, in her Collection with a sub-Collection, saved as
    an asset. Returns her Key, Collection name and file; the scene is empty again, with the 3D
    cursor at CURSOR."""
    ch = Character.new("Chika", "KK", tmp_path)
    rig = bpy.data.objects.new("Rig", bpy.data.armatures.new("Rig"))
    body = bpy.data.objects.new("Body", bpy.data.meshes.new("Body"))
    body.parent = rig
    rig.location = (0.0, 0.0, 0.5)
    ch.add_part(rig, "rig")
    ch.add_part(body, "body")
    own = ch.add_collection(bpy.context.scene.collection)
    for obj in (rig, body):
        own.objects.link(obj)
    sub = bpy.data.collections.new("Junk Chika")
    sub[character.KEY], sub[character.SUB_COLLECTION] = ch.key, "junk"
    own.children.link(sub)
    own.asset_mark()
    key, name, path = ch.key, own.name, tmp_path / "chika.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(path))
    bpy.ops.wm.read_homefile(use_empty=True)
    bpy.context.scene.cursor.location = CURSOR
    return key, name, path


def _link(path, name, instance=True):
    bpy.ops.wm.link(filepath=f"{path}/Collection/{name}", directory=f"{path}/Collection/", filename=name,
                    instance_collections=instance)


def _run_timer():
    """What the import's timer does, if the import started it. Whether it did."""
    if not bpy.app.timers.is_registered(linked_override.override_pending):
        return False
    bpy.app.timers.unregister(linked_override.override_pending)
    linked_override.override_pending()
    return True


def _instances():
    return [o for o in bpy.context.scene.objects if o.instance_type == "COLLECTION" and o.instance_collection]


def test_a_dropped_instance_becomes_an_editable_override_where_it_was_dropped(tmp_path):
    key, name, path = _saved_character(tmp_path)
    _link(path, name)
    assert len(_instances()) == 1
    assert _run_timer()
    assert not _instances(), "the instance empty is removed"
    ch = Character(key)
    own = ch.collection
    assert own.override_library is not None and not own.override_library.is_system_override
    assert own in list(bpy.context.scene.collection.children)
    for obj in (ch.rig, ch.body):
        assert obj.override_library is not None and not obj.override_library.is_system_override, obj.name
    assert tuple(ch.rig.matrix_world.translation) == pytest.approx((2.0, 1.0, 0.5))
    assert ch.body.parent == ch.rig


def test_a_collection_linked_without_an_instance_is_overridden_in_its_place(tmp_path):
    key, name, path = _saved_character(tmp_path)
    _link(path, name, instance=False)
    assert _run_timer()
    children = list(bpy.context.scene.collection.children)
    assert [c.library for c in children] == [None]
    assert children[0] == Character(key).collection and children[0].override_library is not None
    assert tuple(Character(key).rig.matrix_world.translation) == pytest.approx((0.0, 0.0, 0.5))


def test_switched_off_it_stays_linked(tmp_path, switched_on):
    _, name, path = _saved_character(tmp_path)
    switched_on.override_linked_characters = False
    _link(path, name)
    assert not _run_timer()
    assert len(_instances()) == 1
    assert not [c for c in bpy.data.collections if c.override_library]


def test_an_instance_from_before_stays_an_instance(tmp_path, switched_on):
    key, name, path = _saved_character(tmp_path)
    switched_on.override_linked_characters = False
    _link(path, name)
    earlier = _instances()[0].name
    switched_on.override_linked_characters = True
    _link(path, name)
    assert _run_timer()
    assert [o.name for o in _instances()] == [earlier]
    assert Character(key).collection.override_library is not None


def test_a_script_linking_a_character_keeps_it_linked(tmp_path):
    _, name, path = _saved_character(tmp_path)
    with bpy.data.libraries.load(str(path), link=True) as (src, dst):
        dst.collections = [name]
    bpy.context.scene.collection.children.link(dst.collections[0])
    assert not _run_timer()
    assert not [c for c in bpy.data.collections if c.override_library]


def test_an_appended_character_is_left_alone(tmp_path):
    key, name, path = _saved_character(tmp_path)
    bpy.ops.wm.append(filepath=f"{path}/Collection/{name}", directory=f"{path}/Collection/", filename=name)
    assert not _run_timer()
    assert Character(key).collection.library is None and Character(key).collection.override_library is None
