# The adapters skin with weights that add up to 1

The KK, KKS and SVS adapters skin each readable mesh themselves, from its stored vertices, its bind poses and its bone weights (the mirrored skin matrices of [ADR 0048](0048-the-body-is-skinned-with-mirrored-skin-matrices.md) need it), and bake its shape keys the same way. They added up the weighted skin matrices without dividing by the weights' total. Unity divides by it when it skins, so a mesh whose weights add up to a little more or less than 1 looks right in the game, but the adapters moved its vertices towards or away from the Character's origin.

A face mesh sits about 1.4 m up, so the error is large there. Issue 7's "Modified headmod" has three vertices in the middle of its upper lip weighted to `cf_J_MouthMove` and `cf_J_Mouthup`, with weights adding up to 1.008 and 1.018. They were exported 11 to 26 mm too high, a fold up into the lip. The game's own meshes on the Sample Cards all add up to 1.

Now each adapter divides a readable mesh's weights by their total as soon as it reads them (`AdapterKit.SkinWeights`, covered by the Core tests). Mirroring, skinning, the shape-key bakes and the weights written all use the divided weights. Only the weights skinning uses count: those above 0, on a bone the mesh has. A vertex with no weight is left as it is, and the Core fails the export on it as before. Meshes the adapters can't read are skinned by Unity (`BakeMesh`), which already divides.

## Considered Options

- **Divide only in the skinning**: the positions would be right, but SkinMirror would weigh the bones by the undivided weights.
- **Leave it to the Core**: the Core already divides the weights it writes, but the positions and shape keys are skinned in the adapters before it sees them.
- **Divide the weights as they are read (chosen)**: every later step sees the weights Unity skins with.

## Consequences

- Exports of the Sample Cards don't change: their weights already add up to 1.
- Mod meshes with weights that don't add up to 1 now export as the game shows them.
