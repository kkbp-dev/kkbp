"""The Import Options on the scene: a property group generated from the declarations.

Current values live on the scene (`scene.kkbp_options`), so a .blend remembers how it was imported.
The group is rebuilt only when the declared options change, for example after the hooks folder is
reloaded. Blender keeps scene values as ID properties under each option's name, so values for
options whose names haven't changed survive a rebuild.
"""

from __future__ import annotations

import bpy

from .. import settings
from ..export_ready import ARMATURE, NOT_FOR_FBX_EXPORT, for_fbx_export, migrate_defaults
from ..pipeline import hooks
from ..pipeline.options import resolve
from ..pipeline.run import declared_options
from ..pipeline.steps import BUILTIN_HOOKS, STEPS

_registered = None  # (signature, class)


def owners(values: dict | None = None) -> list[tuple[str, list]]:
    """[(owner, [Option, ...]), ...]: each Step's and Hook's options, for the panel. The built-in Hooks
    come in the order they run (BUILTIN_HOOKS), then the user Hooks in the order they registered.

    A choice several built-in Hooks share as their switch (Armature) is listed once, under its own
    label, where the first of them runs, with the other options of every Hook it switches right
    below it. Given the panel's current `values`, those show only while their Hook is on, and the
    Hooks that don't run For FBX export show none then (ADR 0063)."""
    ordered = hooks.builtin_in_order(BUILTIN_HOOKS) + [h for h in hooks.registered() if not h.builtin]
    out = [(s.label or f"Step {s.name}", list(s.options)) for s in STEPS if s.options]
    done = set()
    for h in ordered:
        if h.switch_on:
            if h.switch.name in done:
                continue
            done.add(h.switch.name)
            out.append((h.switch.label, [h.switch]))
            for shared in [g for g in ordered if g.switch is h.switch]:
                options = list(shared.options)
                if options and (values is None or shared.switched_on(values)):
                    out.append((shared.name, options))
            continue
        if values is not None and h.builtin and h.name in NOT_FOR_FBX_EXPORT and for_fbx_export(values):
            continue
        if h.all_options:
            out.append((h.name, list(h.all_options)))
    return out


def rebuild(force=False):
    """(Re)registers `Scene.kkbp_options` for the options declared now, with Preferences defaults."""
    global _registered
    declared = declared_options(STEPS, hooks.registered())
    defaults = resolve(declared, settings.option_defaults())
    signature = tuple((o.name, o.kind, o.label, o.description, o.choices, o.min, o.max, defaults[o.name])
                      for o in declared)
    if _registered and _registered[0] == signature and not force:
        return
    unregister()
    cls = type("KKBP_PG_import_options", (bpy.types.PropertyGroup,),
               {"__annotations__": {o.name: _property(o, defaults[o.name]) for o in declared}})
    bpy.utils.register_class(cls)
    bpy.types.Scene.kkbp_options = bpy.props.PointerProperty(type=cls)
    _registered = (signature, cls)


def unregister():
    global _registered
    if _registered:
        del bpy.types.Scene.kkbp_options
        bpy.utils.unregister_class(_registered[1])
        _registered = None


def scene_values(scene) -> dict:
    """The options the user has set on this scene; the rest come from Preferences at import. A scene
    saved with the old `use_rigify` switch set gives the Armature choice."""
    group = getattr(scene, "kkbp_options", None)
    if group is None:
        return {}
    values = {n: getattr(group, n) for n in _names() if group.is_property_set(n)}
    old = group.get("use_rigify")
    if old is not None and ARMATURE.name in _names() and ARMATURE.name not in values:
        values[ARMATURE.name] = migrate_defaults({"use_rigify": bool(old)})[ARMATURE.name]
    return values


def all_values(scene) -> dict:
    group = getattr(scene, "kkbp_options", None)
    return {n: getattr(group, n) for n in _names()} if group is not None else {}


def _names():
    return [entry[0] for entry in _registered[0]] if _registered else []


def _property(option, default):
    common = {"name": option.label, "description": option.description, "default": default}
    if option.kind == "bool":
        return bpy.props.BoolProperty(**common)
    if option.kind == "int":
        return bpy.props.IntProperty(**common, **_limits(option))
    if option.kind == "float":
        return bpy.props.FloatProperty(**common, **_limits(option))
    if option.kind == "choice":
        return bpy.props.EnumProperty(items=[(i, label, desc) for i, label, desc in option.choices], **common)
    return bpy.props.StringProperty(**common)


def _limits(option):
    out = {}
    if option.min is not None:
        out["min"] = option.min
    if option.max is not None:
        out["max"] = option.max
    return out
