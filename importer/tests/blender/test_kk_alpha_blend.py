"""KK and KKS blend alpha on gamma-encoded colours, Blender in linear light: `.KK alphamask parser`
turns the light image's alpha a into 1 - (1 - a)^2.2, so a black layer over a lit one lets through on
screen what it lets through in the game (ADR 0076). Alpha under 0.05 still draws nothing."""

import bpy
import pytest

from conftest import submodule

templates = submodule("templates")

PARSER = ".KK alphamask parser"


def _shown(light_alpha):
    """The parser's output for `light_alpha`, with the Outfit's alpha mask showing everything: baked
    from an emission on a plane, so it is what Blender's shader gives."""
    group = templates._library_group(PARSER)
    mat = bpy.data.materials.new("alpha probe")
    nt = mat.node_tree
    nt.nodes.clear()
    node = nt.nodes.new("ShaderNodeGroup")
    node.node_tree = group
    node.inputs["Alphamask color"].default_value = (1.0, 1.0, 1.0, 1.0)
    node.inputs["Alphamask alpha"].default_value = 1.0
    node.inputs["Light image alpha"].default_value = light_alpha
    node.inputs["Force visibility?"].default_value = 2.0
    emit = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(node.outputs["Value"], emit.inputs["Color"])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(emit.outputs[0], out.inputs["Surface"])
    image = bpy.data.images.new("alpha probe", 4, 4, float_buffer=True)
    target = nt.nodes.new("ShaderNodeTexImage")
    target.image = image
    nt.nodes.active = target

    bpy.ops.mesh.primitive_plane_add()
    plane = bpy.context.active_object
    plane.data.materials.append(mat)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 1
    bpy.ops.object.bake(type="EMIT")
    value = image.pixels[0]
    bpy.data.objects.remove(plane)
    return value


@pytest.mark.parametrize("alpha", [0.25, 0.5, 0.81, 1.0])
def test_light_alpha_shows_what_gamma_blending_shows(empty_scene, alpha):
    assert _shown(alpha) == pytest.approx(1 - (1 - alpha) ** 2.2, abs=1e-3)


def test_alpha_under_the_cutoff_draws_nothing(empty_scene):
    assert _shown(0.04) == 0.0
    assert _shown(0.0) == 0.0
