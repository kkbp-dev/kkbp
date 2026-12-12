"""Setup: what the panel's Pillow buttons do once the wheel is in place (ADR 0073).

Blender installs the Pillow wheel the manifest names, then Blender's Rigify add-on is turned on and
kept on in the user's Preferences, so the Rigify Hook finds it on at every import. Both buttons, the
download and the local file, end here; so do the test harness and the in-Blender tests, which set up
their fresh profiles the way a user does.
"""

from __future__ import annotations

from dataclasses import dataclass

from . import compat, pillow


@dataclass(frozen=True)
class SetupResult:
    pillow: bool  # whether Pillow now loads
    rigify: str | None  # what compat.keep_rigify_on did; None if it didn't run
    rigify_error: str | None = None  # why Rigify couldn't be turned on

    def message(self) -> str:
        """The report for the user (reports stay English, like the log)."""
        if not self.pillow:
            return "Blender didn't install the Pillow wheel. Restart Blender and try again."
        if self.rigify_error:
            return f"Pillow is installed. Blender's Rigify add-on couldn't be turned on: {self.rigify_error}"
        return "Pillow is installed" + {
            compat.RIGIFY_WAS_ON: "",
            compat.RIGIFY_SAVED: "; Blender's Rigify add-on is on, saved in Preferences",
            compat.RIGIFY_AUTOSAVE: "; Blender's Rigify add-on is on, kept when Preferences are saved at quit",
            compat.RIGIFY_UNSAVED: "; Blender's Rigify add-on is on. Save Preferences to keep it on",
        }[self.rigify]

    @property
    def level(self) -> str:
        """The report's type: INFO when everything is set up for good, else WARNING or ERROR."""
        if not self.pillow:
            return "ERROR"
        return "WARNING" if self.rigify_error or self.rigify == compat.RIGIFY_UNSAVED else "INFO"


def finish() -> SetupResult:
    """Installs the wheel the manifest names and, once Pillow loads, keeps Rigify on. A Rigify that
    won't turn on doesn't undo the Pillow install: the Rigify Hook tries again at import."""
    if not pillow.install_from_manifest():
        return SetupResult(pillow=False, rigify=None)
    try:
        return SetupResult(pillow=True, rigify=compat.keep_rigify_on())
    except Exception as ex:  # noqa: BLE001 - any failure of Rigify's register() is reported, not raised
        return SetupResult(pillow=True, rigify=None, rigify_error=str(ex))
