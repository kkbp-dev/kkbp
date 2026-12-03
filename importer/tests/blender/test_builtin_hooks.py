"""The built-in Hooks as registered by the add-on (docs/design/hooks-and-tools.md)."""

from conftest import submodule

hooks = submodule("pipeline.hooks")
steps = submodule("pipeline.steps")
ui_options = submodule("ui.options")


def test_every_built_in_hook_is_in_the_fixed_order_and_has_a_switch():
    builtin = [h for h in hooks.registered() if h.builtin]
    ordered = hooks.builtin_in_order(steps.BUILTIN_HOOKS)  # raises if one is missing from the list
    assert [h.name for h in ordered] == [n for n in steps.BUILTIN_HOOKS if n in {h.name for h in builtin}]
    for h in builtin:
        assert h.switch is not None, f"built-in Hook {h.name} has no switch"
        assert h.source.rpartition(".builtin.")[1], f"built-in Hook {h.name} isn't in builtin/"


def test_the_panel_lists_the_built_in_hooks_in_the_order_they_run():
    """The Import for choice comes first, with Export Prep's options right below it as "FBX options";
    the other built-in Hooks follow in the order they run (ADR 0063)."""
    names = {h.name for h in hooks.registered() if h.builtin}
    owned = ui_options.owners()
    assert [owner for owner, _ in owned[:2]] == ["Import for", "FBX options"]
    assert [o.name for o in owned[0][1]] == ["armature"]
    listed = [owner for owner, _ in owned[2:] if owner in names]
    expected = [n for n in steps.BUILTIN_HOOKS if n in names and n not in ("Rigify", "Export Prep")]
    expected.remove("Separate Clothing")  # it runs before Outlines, but the panel shows it below
    expected.insert(expected.index("Outlines") + 1, "Separate Clothing")
    assert listed == expected
    assert listed[-1] == "Delete default scene"
    assert steps.BUILTIN_HOOKS.index("Separate Clothing") < steps.BUILTIN_HOOKS.index("Outlines")


def test_the_panel_shows_the_fbx_options_only_for_fbx_export():
    hidden = {"Convert shaders", "Outlines", "Face cards", "Separate Eyes", "Low poly", "Sun"}

    def owners(armature):
        return [owner for owner, _ in ui_options.owners({"armature": armature})]

    assert "FBX options" not in owners("rigify") and "FBX options" not in owners("fk")
    for_export = owners("fbx_export")
    assert for_export[:2] == ["Import for", "FBX options"]
    assert not hidden & set(for_export)
    assert hidden <= set(owners("rigify"))
