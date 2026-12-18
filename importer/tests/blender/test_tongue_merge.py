"""The rigged tongue's weights on a head tongue with other vertices: a head mod's own tongue (issue 53,
ADR 0077)."""

from types import SimpleNamespace

import bpy
import pytest
from mathutils import Vector

from conftest import submodule

mesh_steps = submodule("steps.mesh")
editing = submodule("editing").editing
context = submodule("pipeline.context")


def _strip(name, length, rows, offset=(0.0, 0.0, 0.0), reverse=False):
    """A flat strip along Y, `length` long, with `rows` rows of two vertices, moved by `offset`; with
    `reverse`, its vertices are listed from the far end."""
    order = list(range(rows))[::-1] if reverse else list(range(rows))
    points = [(x + offset[0], length * r / (rows - 1) + offset[1], offset[2]) for r in order for x in (0.0, 0.01)]
    index = {(r, side): i * 2 + side for i, r in enumerate(order) for side in (0, 1)}
    faces = [(index[r, 0], index[r, 1], index[r + 1, 1], index[r + 1, 0]) for r in range(rows - 1)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _weights(obj, vertex):
    names = {g.index: g.name for g in obj.vertex_groups}
    return {names[g.group]: g.weight for g in obj.data.vertices[vertex].groups}


@pytest.fixture
def tongues():
    """A rigged tongue 4 cm long weighted from bone `root` at its start to `tip` at its end, and a
    longer head tongue elsewhere with more rows, listed the other way round, weighted to the mouth."""
    rigged = _strip("rigged", 0.04, 5)
    root, tip = rigged.vertex_groups.new(name="root"), rigged.vertex_groups.new(name="tip")
    for v in rigged.data.vertices:
        t = v.co.y / 0.04
        root.add([v.index], 1 - t, "REPLACE")
        tip.add([v.index], t, "REPLACE")
    head = _strip("head", 0.06, 9, offset=(0.1, 0.2, 0.3), reverse=True)
    head.vertex_groups.new(name="cavity").add(list(range(len(head.data.vertices))), 1.0, "REPLACE")
    yield rigged, head
    for obj in (rigged, head):
        mesh = obj.data
        bpy.data.objects.remove(obj)
        bpy.data.meshes.remove(mesh)


def test_the_box_fit_puts_one_bounding_box_on_the_other(tongues):
    rigged, head = tongues
    fit = mesh_steps._box_fit(rigged.data, head.data)
    assert (fit(Vector((0.0, 0.0, 0.0))) - Vector((0.1, 0.2, 0.3))).length < 1e-6
    assert (fit(Vector((0.01, 0.04, 0.0))) - Vector((0.11, 0.26, 0.3))).length < 1e-6
    # Both strips are flat in Z: that axis is only moved, not scaled.
    assert fit(Vector((0.0, 0.0, 0.5))).z == pytest.approx(0.8)


def test_the_head_tongue_takes_the_weights_of_the_nearest_points_on_the_fitted_rigged_tongue(tongues):
    rigged, head = tongues
    gap = mesh_steps._transfer_weights(rigged, head, mesh_steps._box_fit(rigged.data, head.data))
    assert gap < 1e-6
    for v in head.data.vertices:
        t = (v.co.y - 0.2) / 0.06  # how far along the head tongue
        w = _weights(head, v.index)
        assert set(w) <= {"root", "tip"}, w  # the mouth weights are gone
        assert w.get("root", 0.0) == pytest.approx(1 - t, abs=1e-4), (v.index, w)
        assert w.get("tip", 0.0) == pytest.approx(t, abs=1e-4), (v.index, w)


def test_the_gap_is_how_far_the_head_tongue_strays_from_the_fitted_rigged_one(tongues):
    rigged, head = tongues
    # One vertex 5 mm off the plane: the fitted rigged tongue sits halfway, 2.5 mm from every vertex.
    head.data.vertices[8].co.z += 0.005
    gap = mesh_steps._transfer_weights(rigged, head, mesh_steps._box_fit(rigged.data, head.data))
    assert 0.002 < gap < 0.005


def test_the_tongue_bones_move_by_the_same_fit(tongues):
    rigged, head = tongues
    armature = bpy.data.objects.new("armature", bpy.data.armatures.new("armature"))
    bpy.context.scene.collection.objects.link(armature)
    try:
        with editing(armature, "EDIT"):
            for name, (a, b) in {"root": ((0.005, 0.0, 0.0), (0.005, 0.02, 0.0)),
                                 "other": ((0.0, 0.0, 0.0), (0.0, 0.0, 0.1))}.items():
                bone = armature.data.edit_bones.new(name)
                bone.head, bone.tail = a, b
        mesh_steps._move_bones(armature, {"root"}, mesh_steps._box_fit(rigged.data, head.data))
        bones = armature.data.bones
        assert (bones["root"].head_local - Vector((0.105, 0.2, 0.3))).length < 1e-6
        assert (bones["root"].tail_local - Vector((0.105, 0.23, 0.3))).length < 1e-6
        assert (bones["other"].tail_local - Vector((0.0, 0.0, 0.1))).length < 1e-6  # not a tongue bone
    finally:
        data = armature.data
        bpy.data.objects.remove(armature)
        bpy.data.armatures.remove(data)


def test_a_rigged_tongue_with_no_head_tongue_stays_as_the_characters_tongue(tongues, monkeypatch):
    rigged, head = tongues
    rigged["id"] = "o_tang"
    rigged.data.materials.append(bpy.data.materials.new("cf_m_tang"))
    weights = {v.index: _weights(rigged, v.index) for v in rigged.data.vertices}
    # The head mod has no tongue: only the rigged one carries the tongue Material Role.
    monkeypatch.setattr(mesh_steps, "_meshes", lambda ch: [rigged, head])
    monkeypatch.setattr(mesh_steps, "_role", lambda bundle, material: "tongue" if material is not None else None)
    bones = [SimpleNamespace(id="root", parent=None), SimpleNamespace(id="tip", parent="root")]
    skeleton = SimpleNamespace(bones=bones, by_role=lambda role: bones[0] if role == "tongue_root" else None)
    ctx = SimpleNamespace(character=None, bundle=SimpleNamespace(skeleton=skeleton), log=context.ImportLog())
    mesh_steps.merge_rigged_tongue(ctx)
    assert rigged.name in bpy.data.objects
    assert {v.index: _weights(rigged, v.index) for v in rigged.data.vertices} == weights
    assert not ctx.log.warnings
    assert any("no tongue of its own" in line and "o_tang" in line for line in ctx.log.lines), ctx.log.lines
