# A linked Character becomes an editable library override

A Character's Collection is an asset (character.md). Dropped into another file with the Asset Browser's Link method, or brought in with File > Link, it arrives as an instance empty, or as a linked Collection, that can't be posed or moved part by part. Users then made it a library override by hand, with Library Override > Make > Selected & Content in the Outliner. Blender has no import method that does this: the Asset Browser offers Link, Append, Append (Reuse Data) and Pack.

While the add-on is enabled, and its preference "Override linked Characters" is on (the default), KKBP makes the override itself (`linked_override.py`):

- Blender calls `blend_import_pre` and `blend_import_post` around every link and append. The pre handler notes each scene's instance empties and linked Collections. The post handler notes the linked Character Collections the import brought in: a Collection with a Character Key and no sub-Collection mark.
- The post handler runs inside the operator that links, and an Asset Browser drop makes its instance empty only after that, so the override is made from a timer a moment later. It overrides what the import placed: an instance empty that wasn't there before, of a noted Collection, or a noted Collection put in the scene's Collections. An instance or a linked Collection that was there before stays as it is.
- `override_hierarchy_create(..., do_fully_editable=True)` makes every override editable, as Selected & Content does. A second Selected & Content changes nothing after it: no override is left a system override.
- That call leaves the instance empty in the scene and the overrides where the Character was in its own file. KKBP moves the overrides with no parent to where the empty showed the Character (the empty's transform less the Collection's instance offset) and removes the empty. A Collection linked without an instance is overridden in the Collections it was put in, and the linked one leaves them.
- An undo step is added after the override. Without it, undoing the next operation would also take the override back, to the instance the drop made.

A script that links with `bpy.data.libraries.load` gets a linked Collection as it asked: that import passes only `LINK` among its options, none of `USE_ACTIVE_COLLECTION` and `COLLECTION_INSTANCE` that the UI's link passes. An append makes local data, which needs no override.

Reset > Selected & Content works on these overrides as on ones made by hand: they stay editable.

## Considered Options

- **Override in the post handler**: it runs inside the linking operator, before an Asset Browser drop has made its instance empty. Rejected.
- **A second pass that clears every system override flag**, as a second Selected & Content by hand does: with `do_fully_editable` there is nothing left for it to change. Left out.
- **Override every instance empty of a linked Character in the scene**: it would also override instances made earlier on purpose, for example with the preference off. Rejected for comparing with what was there before the import.

## Consequences

- With the preference on, a Character can't be dropped as a plain instance while the add-on is enabled; switching the preference off allows it.
- Files without the add-on, or with it disabled, link as Blender does.
- Dropping the same Character twice makes two overrides that share its Character Key, as appending it twice would; the KKBP tools then report that the Character has more than one Body.
