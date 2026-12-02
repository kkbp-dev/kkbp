"""The tools used after an import (docs/design/hooks-and-tools.md). Each works on one Character,
through Character, `ch.bundle()` and the templates module; the operators in ui/tools.py only pick the
Character and report. Their files go into the bundle's Cache, but for Export Prep's, which go into
its `kkbp_blender_export/` (ADR 0063)."""
