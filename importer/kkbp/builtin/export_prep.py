"""Export Prep: the Hook that makes a Character imported For FBX export an Export-ready Character, in
place (ADR 0063). The work is the Export Prep tool's (tools/export_prep/), which the Tools panel also
runs on a Character imported with the FK armature."""

from __future__ import annotations

from ..export_ready import ARMATURE, FBX_EXPORT
from ..pipeline.hooks import hook
from ..pipeline.options import Option
from ..tools import export_prep

TARGET = Option("export_target", str, "vrm", "Target", description="Names and arranges the bones for this program",
                choices=tuple((k, label, "") for k, (label, _) in export_prep.TARGETS.items()))
BONES = Option("export_bones", str, "very_simple", "Bones", choices=export_prep.SIMPLIFY)
ATLAS = Option("export_atlas", str, "atlas", "Atlas", choices=export_prep.ATLAS + export_prep.LATER)
BODY_MASK = Option("export_body_mask", str, "shown", "Body mask", choices=export_prep.BODY_MASK)
ATLAS_SIZE = Option("export_atlas_size", str, str(export_prep.DEFAULT_ATLAS_SIZE), "Largest atlas",
                    description="An object whose atlas would be wider than this gets several atlases. Nothing is "
                                "scaled down",
                    choices=tuple((str(n), f"{n} px", "") for n in export_prep.ATLAS_SIZES))


@hook(name="Export Prep", switch=ARMATURE, switch_on=(FBX_EXPORT,),
      options=(TARGET, BONES, ATLAS, BODY_MASK, ATLAS_SIZE))
def prep(ctx):
    o = ctx.options
    export_prep.prep(ctx.character, o.export_target, o.export_bones, o.export_atlas, log=ctx.log.info,
                     max_atlas=int(o.export_atlas_size), body_mask=o.export_body_mask, bundle=ctx.bundle)
