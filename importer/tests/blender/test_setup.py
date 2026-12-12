"""Setup keeps Blender's Rigify add-on on (setup.py, compat.keep_rigify_on, ADR 0073), and
the Rigify Hook's session-only fallback when it is off. Preferences are saved into this run's own
profile (BLENDER_USER_RESOURCES), never the user's."""

import os
from pathlib import Path

import addon_utils
import bpy
import pytest

from conftest import submodule

compat = submodule("compat")
setup = submodule("setup")
rigify_hook = submodule("builtin.rigify")


def _userpref() -> Path:
    path = Path(bpy.utils.user_resource("CONFIG")) / "userpref.blend"
    # Saving outside this run's profile would change the user's Blender.
    assert path.resolve().is_relative_to(Path(os.environ["BLENDER_USER_RESOURCES"]).resolve()), path
    return path


def _saved_at():
    path = _userpref()
    return path.stat().st_mtime_ns if path.exists() else None


@pytest.fixture
def rigify_off():
    """Rigify off and Preferences with no unsaved change; afterwards Rigify on, as conftest's setup left it."""
    preferences = bpy.context.preferences
    autosave = preferences.use_preferences_save
    addon_utils.disable("rigify", default_set=True)
    compat._rigify_session_only = False
    preferences.is_dirty = False
    assert "rigify" not in preferences.addons
    yield preferences
    preferences.use_preferences_save = autosave
    compat._rigify_session_only = False
    if "rigify" not in preferences.addons:
        addon_utils.enable("rigify", default_set=True, persistent=True)
    preferences.is_dirty = False


def test_the_test_profile_was_set_up_with_rigify_kept_on():
    # conftest enabled KKBP first, an unsaved change, so the setup left Preferences unsaved.
    assert "rigify" in bpy.context.preferences.addons and not compat._rigify_session_only


def test_setup_turns_rigify_on_and_saves_clean_preferences(rigify_off):
    before = _saved_at()
    assert compat.keep_rigify_on() == compat.RIGIFY_SAVED
    assert "rigify" in rigify_off.addons and not rigify_off.is_dirty
    assert _saved_at() != before


@pytest.mark.parametrize("autosave, expected", [(True, "autosave"), (False, "unsaved")])
def test_other_unsaved_changes_are_not_saved(rigify_off, autosave, expected):
    rigify_off.use_preferences_save = autosave
    rigify_off.is_dirty = True  # a change of the user's, not yet saved
    before = _saved_at()
    assert compat.keep_rigify_on() == getattr(compat, f"RIGIFY_{expected.upper()}")
    assert "rigify" in rigify_off.addons and rigify_off.is_dirty
    assert _saved_at() == before


def test_rigify_already_on_changes_nothing():
    preferences = bpy.context.preferences
    preferences.is_dirty = False
    before = _saved_at()
    assert compat.keep_rigify_on() == compat.RIGIFY_WAS_ON
    assert not preferences.is_dirty and _saved_at() == before


def test_rigify_on_for_the_session_only_is_still_saved_by_the_setup(rigify_off):
    assert compat.enable_rigify()
    assert "rigify" in rigify_off.addons and not rigify_off.is_dirty
    before = _saved_at()
    assert compat.keep_rigify_on() == compat.RIGIFY_SAVED
    assert _saved_at() != before
    assert compat.keep_rigify_on() == compat.RIGIFY_WAS_ON


def test_setup_messages():
    assert setup.SetupResult(True, compat.RIGIFY_WAS_ON).message() == "Pillow is installed"
    saved = setup.SetupResult(True, compat.RIGIFY_SAVED)
    assert saved.level == "INFO" and "saved in Preferences" in saved.message()
    unsaved = setup.SetupResult(True, compat.RIGIFY_UNSAVED)
    assert unsaved.level == "WARNING" and "Save Preferences" in unsaved.message()
    failed = setup.SetupResult(True, None, "no Rigify")
    assert failed.level == "WARNING" and failed.message().endswith("no Rigify")
    assert setup.SetupResult(False, None).level == "ERROR"


def test_the_rigify_hook_turns_rigify_on_for_the_session_only_and_warns(rigify_off, tmp_path):
    from bundle_copy import copy_bundle

    from conftest import golden, kkbp

    # Imported here, not through golden_import, whose saved scenes may come from a run with Rigify on.
    copy = copy_bundle(golden("kk"), tmp_path / "kk")
    result = kkbp.api.import_bundle(copy, hooks=["Rigify"], options={"armature": "rigify"})
    assert result.ok, f"{result.failed_step}: {result.error}"
    assert [w for w in result.warnings if rigify_hook.RIGIFY_WAS_OFF in w], result.warnings
    # Not Preferences' unsaved flag: generating a rig sets it, with Rigify on or off.
    assert "rigify" in rigify_off.addons and compat._rigify_session_only
