"""Sun: gives the Character a sun lamp of its own that lights only the Character (issue #10).

The sun is a Part with Part Role `sun`, in the Character's Collection, strength 2. Light linking
makes the Character's Collection its receiver collection, so it lights everything in the
Character's Collection, Parts added later included, and nothing else in the scene. It is parented
to the Character's rig (the armature without Rigify), so it turns with the Character. Run again (Run
Hook), it first removes the Character's sun.
"""

import math

import bpy

from ..pipeline.hooks import hook
from ..pipeline.options import Option

SWITCH = Option("use_sun", bool, False, "Sun",
                description="Gives the character a sun lamp of its own, which lights only this character")

STRENGTH = 2.0
# Where it shines from, relative to the rig (Euler XYZ): set by eye on the KK Golden Sample.
ROTATION = (math.radians(72.9), math.radians(-7.7), math.radians(16.7))
NAME = "Sun {name}"


@hook(name="Sun", switch=SWITCH)
def sun(ctx):
    ch = ctx.character
    _remove(ch.parts("sun"))  # made again by Run Hook: the new sun replaces the old
    obj = add_sun(ch)
    ctx.log.info(f"Added {obj.name}, which lights only {ch.name}")


def add_sun(ch):
    """The Character's sun: a Part in its Collection whose light reaches only that Collection."""
    name = NAME.format(name=ch.name)
    light = bpy.data.lights.new(name, "SUN")
    light.energy = STRENGTH
    obj = bpy.data.objects.new(name, light)
    ch.collection.objects.link(obj)
    control = ch.control
    if control is not None:
        obj.parent = control  # its rotation is then the rig's plus ROTATION
    obj.rotation_euler = ROTATION
    obj.light_linking.receiver_collection = ch.collection
    ch.add_part(obj, "sun")
    return obj


def _remove(suns):
    for obj in suns:
        light = obj.data
        bpy.data.objects.remove(obj)
        if light is not None and light.users == 0:
            bpy.data.lights.remove(light)
