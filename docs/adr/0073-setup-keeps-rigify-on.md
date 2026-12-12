# Setup keeps Blender's Rigify add-on on

The Rigify Hook needs Blender's bundled Rigify add-on, which is off in a new Blender profile. Until now the Hook turned it on for the session only and never saved Preferences (D22), so every session's first import with Rigify warned "Blender's Rigify add-on was off; it is on for this session (Preferences aren't saved)". The warning stood in nearly every import's log, and in the snapshots.

Setup now turns Rigify on and keeps it on. Both Pillow buttons in the panel, Download Pillow and Install Pillow from local file, end in `setup.finish()`. Once Pillow loads, `compat.keep_rigify_on()` enables Rigify with `default_set=True` and saves the user's Preferences, so Rigify stays on in later sessions:

- **Preferences are saved at once only when they hold no other unsaved change.** Saving writes every pending change, so a change the user made and didn't save would be stored with Rigify's entry. When there is one, Preferences are left unsaved. Blender's auto-save (Preferences > Save & Load, on by default) stores Rigify at quit along with the rest; with it off, the button's report asks the user to save Preferences.
- **Rigify on already changes nothing**, unless only the Rigify Hook turned it on this session: it is then kept on as above.
- **A failure to turn Rigify on doesn't undo the Pillow install.** The report says why, and the Hook tries again at import.

The Rigify Hook keeps its session-only fallback. A user who has Pillow from before, or who turned Rigify off since, gets Rigify for that session and a warning naming the fix: "Blender's Rigify add-on was off; it is on for this session. Turn it on in Preferences > Add-ons to keep it on". The Hook itself never saves Preferences, so a choice to turn Rigify off is never undone at import.

The test harness and the in-Blender tests set their fresh profiles up through `setup.finish()`, as a user does, so Rigify is on before their imports and the snapshots have no warning. Their profiles are throwaway folders (`BLENDER_USER_RESOURCES`). Enabling KKBP itself leaves their Preferences unsaved, so they get Rigify for the run without a save.

## Considered Options

- **Enable with `default_set=True` and leave the save to Blender's auto-save.** Nothing is kept when auto-save is off, or when Blender doesn't quit cleanly. Rejected as the only path; it is what happens when Preferences already hold another unsaved change.
- **Always save Preferences.** It would also store whatever else the user changed and hadn't saved. Rejected.
- **The Rigify Hook saves Preferences at import.** It would change the user's Preferences during an import they started for something else, and turn Rigify back on for a user who turned it off. Rejected.
- **A "Turn on Rigify" button in the panel while Rigify is off.** A second setup button for one warning; the warning already says where to turn it on. Left out.

## Consequences

- KKBP saves the user's Blender Preferences once, at setup, when nothing else is pending. This is the only time it does.
- Generating a Rigify rig marks Preferences unsaved, whether Rigify was on before or not, so with auto-save on a Rigify turned on for the session was already stored at quit after a Rigify import. The session-only fallback keeps the Hook's own effect to the session; it doesn't stop auto-save.
- A user who installed Pillow before this change sees the reworded warning until they turn Rigify on in Preferences.
