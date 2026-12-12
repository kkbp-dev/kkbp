"""Gives a bundle copy a Body Without Clothes key (ADR 0072), for tests: the Sample Cards don't use
Pushup, so their Golden Samples have none. No bpy.

The key moves every vertex of the body mesh (the Body Pass mesh with the `body` Material Role)
forward by DELTA. The files it changes are written anew, never in place: a bundle copy's files are
hard links to the Golden Sample's (bundle_copy.py).
"""

import json
import os
import struct
from pathlib import Path

NAME = "Body Without Clothes"
DELTA = (0.0, 0.0, 0.01)  # glTF space: Z is forward
_JSON, _BIN = 0x4E4F534A, 0x004E4942


def add_body_key(bundle: Path) -> str:
    """Adds the key to `bundle`'s body mesh; returns the mesh's Id."""
    bundle = Path(bundle)
    materials = json.loads((bundle / "materials.json").read_text(encoding="utf-8"))["materials"]
    body_material = next(m["id"] for m in materials if m.get("role") == "body")
    meshes = json.loads((bundle / "body.json").read_text(encoding="utf-8"))["meshes"]
    mesh_id = next(m["id"] for m in meshes if body_material in m["materials"])

    gltf, binary = _read_glb(bundle / "body.glb")
    mesh = next(m for m in gltf["meshes"] if m["extras"]["id"] == mesh_id)
    for primitive in mesh["primitives"]:
        count = gltf["accessors"][primitive["attributes"]["POSITION"]]["count"]
        binary += b"\0" * (-len(binary) % 4)
        offset = len(binary)
        binary += struct.pack("<3f", *DELTA) * count
        gltf["bufferViews"].append({"buffer": 0, "byteOffset": offset, "byteLength": 12 * count})
        gltf["accessors"].append({"bufferView": len(gltf["bufferViews"]) - 1, "componentType": 5126, "count": count,
                                  "type": "VEC3", "min": list(DELTA), "max": list(DELTA)})
        primitive.setdefault("targets", []).append({"POSITION": len(gltf["accessors"]) - 1})
    mesh["extras"].setdefault("targetNames", []).append(NAME)
    if "weights" in mesh:
        mesh["weights"].append(0.0)
    gltf["buffers"][0]["byteLength"] = len(binary)
    _replace(bundle / "body.glb", _glb(gltf, binary))

    expressions = json.loads((bundle / "expressions.json").read_text(encoding="utf-8"))
    expressions["expressions"].append({"mesh": mesh_id, "target": NAME, "category": "body", "name": NAME,
                                       "game_name": None})
    _replace(bundle / "expressions.json", json.dumps(expressions, ensure_ascii=False).encode("utf-8"))
    return mesh_id


def _read_glb(path):
    data = path.read_bytes()
    gltf, binary, at = None, b"", 12
    while at < len(data):
        length, kind = struct.unpack_from("<II", data, at)
        chunk = data[at + 8:at + 8 + length]
        if kind == _JSON:
            gltf = json.loads(chunk)
        elif kind == _BIN:
            binary = bytes(chunk)
        at += 8 + length
    return gltf, binary


def _glb(gltf, binary):
    text = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    text += b" " * (-len(text) % 4)
    binary += b"\0" * (-len(binary) % 4)
    total = 12 + 8 + len(text) + 8 + len(binary)
    return (struct.pack("<III", 0x46546C67, 2, total) + struct.pack("<II", len(text), _JSON) + text
            + struct.pack("<II", len(binary), _BIN) + binary)


def _replace(path, data):
    """Writes `path` as a new file, so a hard link to the Golden Sample's file is left alone."""
    temp = path.with_name(path.name + ".new")
    temp.write_bytes(data)
    os.replace(temp, path)
