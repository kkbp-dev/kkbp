"""Import one bundle as a user would (every built-in Hook on with its default) and report what looks
wrong on its face: for checking many face types (headmods) at once (heads.py, scripts/export-heads.sh).

Runs inside Blender, started by heads.py:

    blender --background --factory-startup --python-exit-code 1 --python head_report.py -- \
        --bundle DIR --pillow WHEEL --out FILE --renders PREFIX

It writes a JSON report to FILE and two renders of the face, at rest and with the mouth open, to
PREFIX_rest.png and PREFIX_open.png. The checks:

- the import: whether it ran, the failed Step and every warning;
- spikes: a face vertex far from the middle of its neighbours for the length of its edges (issue 7's
  lip, 26 mm up), at rest and in each expression shape key, the worst for each;
- the face rig: the eye target level with the eyes, and each face control on the skin.
"""

import argparse
import importlib
import json
import os
import sys
import traceback

import addon_utils
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

MODULE = "bl_ext.user_default.kkbp"
# A vertex is a spike when it is this many times its neighbours' edge length, and this many metres,
# off the middle of its neighbours. The game's own face reaches 3.4 times where a closed eye folds the
# lid; issue 7's lip was 6.4 times and 24 mm.
SPIKE_RATIO = 4.0
SPIKE_MIN = 0.003
EYE_LEVEL = 0.002  # metres the eye target may be off the eyes' height
ON_SKIN = 0.004  # metres a face control may be off its place on the skin, beside its own lift


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle", required=True)
    parser.add_argument("--pillow", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--renders", required=True)
    args = parser.parse_args(argv)

    bpy.ops.wm.read_homefile(use_empty=True)
    if addon_utils.enable(MODULE, default_set=True, handle_error=_raise) is None:
        raise SystemExit(f"Could not enable {MODULE}")
    pillow = importlib.import_module(f"{MODULE}.pillow")
    if not pillow.available():
        pillow.use_wheel(args.pillow)
        # Setup, as the panel's Pillow buttons do it: Pillow, then Rigify kept on (ADR 0073).
        if not importlib.import_module(f"{MODULE}.setup").finish().pillow:
            raise SystemExit("Blender didn't install the Pillow wheel")
    kkbp = importlib.import_module(MODULE)
    # As in a user's Blender, where Rigify is usually on: the Hook's note that it turned Rigify on
    # would otherwise be on every head.
    addon_utils.enable("rigify", default_set=True)
    steps = importlib.import_module(f"{MODULE}.pipeline.steps")
    registry = importlib.import_module(f"{MODULE}.pipeline.hooks")
    hooks = [h.name for h in registry.builtin_in_order(steps.BUILTIN_HOOKS)]

    report = {"bundle": args.bundle, "findings": []}
    result = kkbp.api.import_bundle(args.bundle, hooks=hooks)
    report["import"] = {
        "ok": result.ok,
        "failed_step": result.failed_step,
        "error": result.error,
        "warnings": result.warnings,
        "hooks": {h.name: h.status if h.status != "failed" else f"failed: {h.reason}" for h in result.hooks},
        "seconds": round(result.seconds, 1),
    }
    if not result.ok:
        report["findings"].append({"kind": "import failed", "detail": f"{result.failed_step}: {result.error}"})
    for h in result.hooks:
        if h.status == "failed":
            report["findings"].append({"kind": "hook failed", "detail": f"{h.name}: {h.reason}"})
    for w in result.warnings:
        report["findings"].append({"kind": "warning", "detail": w})

    if result.ok:
        ch = importlib.import_module(f"{MODULE}.character").Character(result.character_key)
        for check in (_spikes, _face_rig):
            try:
                check(ch, report)
            except Exception:
                report["findings"].append({"kind": "check failed", "detail": f"{check.__name__}: {traceback.format_exc()}"})
        try:
            _render(ch, args.renders)
        except Exception:
            report["findings"].append({"kind": "render failed", "detail": traceback.format_exc()})

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)


def _face_vertices(ch):
    """Body's vertices on a material whose Material Role is face."""
    face_materials = {m.name for m in ch.materials(roles="face")}
    body = ch.body
    slots = {i for i, s in enumerate(body.material_slots) if s.material is not None and s.material.name in face_materials}
    vertices = set()
    for p in body.data.polygons:
        if p.material_index in slots:
            vertices.update(p.vertices)
    return np.array(sorted(vertices), dtype=np.int64)


def _spikes(ch, report):
    body = ch.body
    mesh = body.data
    face = _face_vertices(ch)
    report["face_vertices"] = int(len(face))
    if not len(face) or mesh.shape_keys is None:
        return
    inside = np.zeros(len(mesh.vertices), dtype=bool)
    inside[face] = True
    edges = np.empty(len(mesh.edges) * 2, dtype=np.int64)
    mesh.edges.foreach_get("vertices", edges)
    edges = edges.reshape(-1, 2)
    edges = edges[inside[edges[:, 0]] & inside[edges[:, 1]]]
    n = len(mesh.vertices)
    count = np.zeros(n)
    np.add.at(count, edges[:, 0], 1)
    np.add.at(count, edges[:, 1], 1)
    has = count > 0

    def measure(co):
        """Each vertex's distance from the middle of its neighbours, and that over the length of the
        neighbours' other edges: a vertex pulled away has long edges of its own, so they can't be the
        measure."""
        sums = np.zeros((n, 3))
        np.add.at(sums, edges[:, 0], co[edges[:, 1]])
        np.add.at(sums, edges[:, 1], co[edges[:, 0]])
        length = np.linalg.norm(co[edges[:, 0]] - co[edges[:, 1]], axis=1)
        total = np.zeros(n)
        np.add.at(total, edges[:, 0], length)
        np.add.at(total, edges[:, 1], length)
        # for vertex a through neighbour b: b's mean edge length without the edge to a
        other = np.maximum(count - 1, 1)
        scale_sum = np.zeros(n)
        np.add.at(scale_sum, edges[:, 0], (total[edges[:, 1]] - length) / other[edges[:, 1]])
        np.add.at(scale_sum, edges[:, 1], (total[edges[:, 0]] - length) / other[edges[:, 0]])
        off = np.zeros(n)
        scale = np.zeros(n)
        off[has] = np.linalg.norm(co[has] - sums[has] / count[has, None], axis=1)
        scale[has] = scale_sum[has] / count[has]
        ratio = np.where(scale > 1e-9, off / np.maximum(scale, 1e-9), 0.0)
        bad = has & (ratio > SPIKE_RATIO) & (off > SPIKE_MIN)
        worst = int(np.argmax(np.where(bad, off, 0.0)))
        return bad, worst, off, ratio

    keys = mesh.shape_keys.key_blocks
    co = np.empty(n * 3)
    rest_bad, rest_worst, rest_off, rest_ratio = None, 0, None, None
    worst_by_key = []
    for i, key in enumerate(keys):
        key.data.foreach_get("co", co)
        bad, worst, off, ratio = measure(co.reshape(-1, 3))
        if i == 0:
            rest_bad, rest_off = bad, off
            report["rest_spikes"] = int(bad.sum())
            if bad.any():
                report["findings"].append({
                    "kind": "spike at rest",
                    "detail": f"{int(bad.sum())} face vertices, the worst (vertex {worst}) {off[worst] * 1000:.1f} mm "
                              f"off its neighbours ({ratio[worst]:.1f} times its edges)"})
            continue
        new = bad & ~rest_bad  # spikes the key makes, not the rest shape's
        if new.any():
            w = int(np.argmax(np.where(new, off, 0.0)))
            worst_by_key.append((float(off[w]), key.name, int(new.sum()), w, float(ratio[w])))
    worst_by_key.sort(reverse=True)
    report["keys_with_spikes"] = [{"key": k, "vertices": c, "worst_mm": round(o * 1000, 1)} for o, k, c, _, _ in worst_by_key]
    if worst_by_key:
        o, k, c, w, r = worst_by_key[0]
        report["findings"].append({
            "kind": "spike in a shape key",
            "detail": f"{len(worst_by_key)} keys; the worst, {k!r}: {c} vertices, vertex {w} {o * 1000:.1f} mm off its "
                      f"neighbours ({r:.1f} times its edges)"})


def _face_rig(ch, report):
    rig = ch.rig
    if rig is None:
        return
    names = importlib.import_module(f"{MODULE}.builtin.rigify.names")
    eyes = importlib.import_module(f"{MODULE}.builtin.rigify.finish.face.eyes")
    controls = importlib.import_module(f"{MODULE}.builtin.rigify.finish.face.controls")
    bones = rig.data.bones
    if names.EYE_TARGET_BONE not in bones:
        report["findings"].append({"kind": "face rig missing", "detail": "the rig has no eye target"})
        return
    bpy.context.view_layer.update()
    measured = eyes.measure(ch.body)
    if measured:
        z = (measured["L"].centre.z + measured["R"].centre.z) / 2
        target = rig.matrix_world @ bones[names.EYE_TARGET_BONE].head_local
        report["eye_target_off_mm"] = round((target.z - z) * 1000, 1)
        if abs(target.z - z) > EYE_LEVEL:
            report["findings"].append({"kind": "face rig off the eyes",
                                       "detail": f"eye target {(target.z - z) * 1000:+.1f} mm from the eyes' height"})
    depsgraph = bpy.context.evaluated_depsgraph_get()
    mesh = ch.body.evaluated_get(depsgraph).to_mesh()
    mesh.transform(ch.body.matrix_world)
    bvh = BVHTree.FromPolygons([v.co.copy() for v in mesh.vertices], [tuple(p.vertices) for p in mesh.polygons])
    off = {}
    for bone in bones:
        if (not bone.name.startswith(names.FACE_CONTROL_PREFIX)
                or bone.name in (names.FACE_PROPERTIES_BONE, names.FACE_BOARD_BONE)):
            continue
        if bone.name == controls.bone_name("emote"):
            continue  # set 2 cm above the middle brow control, not cast onto the skin
        head = rig.matrix_world @ bone.head_local
        hit, *_ = bvh.ray_cast(Vector((head.x, -2.0, head.z)), Vector((0.0, 1.0, 0.0)))
        if hit is None:
            off[bone.name] = None
            continue
        d = head.y - (hit.y - controls.LIFT)
        if abs(d) > ON_SKIN:
            off[bone.name] = round(d * 1000, 1)
    if off:
        report["findings"].append({"kind": "face control off the skin",
                                   "detail": ", ".join(f"{k} {'misses the face' if v is None else f'{v:+.1f} mm'}"
                                                       for k, v in off.items())})


def _render(ch, prefix):
    rig, body = ch.rig, ch.body
    names = importlib.import_module(f"{MODULE}.builtin.rigify.names")
    controls = importlib.import_module(f"{MODULE}.builtin.rigify.finish.face.controls")
    scene = bpy.context.scene
    engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
    scene.render.resolution_x = scene.render.resolution_y = 360
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = 16
    world = scene.world or bpy.data.worlds.new("Head report")
    scene.world = world
    world.color = (0.3, 0.3, 0.32)
    head = Vector((0.0, 0.0, 0.0))
    if rig is not None and names.EYE_TARGET_BONE in rig.data.bones:
        target = rig.matrix_world @ rig.data.bones[names.EYE_TARGET_BONE].head_local
        head = Vector((0.0, 0.0, target.z - 0.03))
    else:
        co = np.array([tuple(body.matrix_world @ v.co) for v in body.data.vertices])
        head = Vector((0.0, 0.0, float(co[:, 2].max()) - 0.12))
    camera = bpy.data.objects.new("Head report camera", bpy.data.cameras.new("Head report camera"))
    scene.collection.objects.link(camera)
    camera.data.lens = 85
    scene.camera = camera
    camera.location = head + Vector((0.0, -0.75, 0.0))
    camera.rotation_euler = (head - camera.location).to_track_quat("-Z", "Y").to_euler()
    light = bpy.data.objects.new("Head report light", bpy.data.lights.new("Head report light", "SUN"))
    scene.collection.objects.link(light)
    light.rotation_euler = (0.9, 0.0, 0.3)
    # Hide the rig's widgets and board, so the face shows.
    if rig is not None:
        rig.hide_render = True
    scene.render.filepath = prefix + "_rest.png"
    bpy.ops.render.render(write_still=True)
    jaw = rig.pose.bones.get(controls.bone_name("jaw")) if rig is not None else None
    if jaw is not None:
        jaw.location[1] = -0.016
        bpy.context.view_layer.update()
        scene.render.filepath = prefix + "_open.png"
        bpy.ops.render.render(write_still=True)


def _raise(ex):
    raise ex


if __name__ == "__main__":
    main()
