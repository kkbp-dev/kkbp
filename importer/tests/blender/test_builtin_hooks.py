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
    """Rigify and Export Prep share the Armature choice, listed once where Rigify runs, with Export
    Prep's options right below it (ADR 0063)."""
    names = {h.name for h in hooks.registered() if h.builtin}
    owned = ui_options.owners()
    listed = [owner for owner, _ in owned if owner in names | {"Armature"}]
    expected = [n for n in steps.BUILTIN_HOOKS if n in names and n != "Export Prep"]
    expected = [("Armature", "Export Prep") if n == "Rigify" else (n,) for n in expected]
    assert listed == [n for group in expected for n in group]
    assert listed[-1] == "Delete default scene"
    assert [o.name for owner, options in owned if owner == "Armature" for o in options] == ["armature"]


def test_the_panel_shows_export_prep_options_only_for_fbx_export():
    def owners(armature):
        return [owner for owner, _ in ui_options.owners({"armature": armature})]

    assert "Export Prep" not in owners("rigify") and "Export Prep" not in owners("fk")
    for_export = owners("fbx_export")
    assert "Export Prep" in for_export
    assert not {"Convert shaders", "Outlines", "Low poly"} & set(for_export)
    assert {"Convert shaders", "Outlines", "Low poly"} <= set(owners("rigify"))
