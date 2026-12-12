using System.Collections.Generic;
using KKBP.Exporter.Core;
using UnityEngine;

namespace KKBP.Exporter
{
    /// <summary>
    /// The Body Without Clothes key (ADR 0072): the Body Pass meshes as the game draws them with every
    /// clothes slot off. Mods such as Pushup reshape the body under clothes by moving its bones (Pushup
    /// rewrites the bust sliders whenever the top or bra goes on or off, from a hook on
    /// SetClothesState), so taking the clothes off in the game undoes them, with no need to know the mod.
    ///
    /// Both shapes are read the same way, from Unity's own skinning (BakeMesh) after the same settle, so
    /// only what the clothes changed is left; a vertex that moves less than <see cref="Floor"/> counts
    /// as still, which keeps physics' small differences between two settles out of the key.
    /// </summary>
    internal sealed class BareBody
    {
        public const string Name = "Body Without Clothes";

        /// <summary>The least a vertex must move to be in the key, in metres.</summary>
        public const float Floor = 1e-4f;

        private readonly ChaControl cha;
        private readonly Rig rig;
        private readonly List<CapturedMesh> meshes = new List<CapturedMesh>();
        private readonly List<Shape> dressed = new List<Shape>();
        private byte[] saved;

        private struct Shape
        {
            public Vector3[] Positions;
            public Vector3[] Normals;
        }

        public BareBody(ChaControl cha, Rig rig, IEnumerable<CapturedMesh> captured)
        {
            this.cha = cha;
            this.rig = rig;
            foreach (var m in captured)
            {
                var smr = m.Renderer as SkinnedMeshRenderer;
                if (smr != null && smr.enabled && smr.gameObject.activeInHierarchy)
                {
                    meshes.Add(m);
                }
            }
        }

        /// <summary>True when there is something to read.</summary>
        public bool Any
        {
            get { return meshes.Count > 0; }
        }

        /// <summary>Reads the meshes as they are now, dressed, then takes every clothes slot off.</summary>
        public void Undress()
        {
            dressed.Clear();
            foreach (var m in meshes)
            {
                dressed.Add(Read(m));
            }
            saved = (byte[])cha.fileStatus.clothesState.Clone();
            cha.SetClothesStateAll(3);
        }

        /// <summary>Reads the meshes undressed and adds the key to each one it moves; returns how many.</summary>
        public int AddKeys()
        {
            int added = 0;
            for (int i = 0; i < meshes.Count; i++)
            {
                var bare = Read(meshes[i]);
                var before = dressed[i];
                if (bare.Positions.Length != before.Positions.Length)
                {
                    continue;
                }
                int count = bare.Positions.Length;
                var morph = new Core.MorphData
                {
                    Category = ExpressionCategory.Body,
                    ExpressionName = Name,
                    PositionDeltas = new Vec3[count],
                    NormalDeltas = bare.Normals.Length == count && before.Normals.Length == count ? new Vec3[count] : null,
                };
                bool moves = false;
                for (int v = 0; v < count; v++)
                {
                    var d = bare.Positions[v] - before.Positions[v];
                    if (d.magnitude < Floor)
                    {
                        continue;
                    }
                    moves = true;
                    morph.PositionDeltas[v] = Seam.V3(d);
                    if (morph.NormalDeltas != null)
                    {
                        morph.NormalDeltas[v] = Seam.V3(bare.Normals[v] - before.Normals[v]);
                    }
                }
                if (moves)
                {
                    meshes[i].Data.Morphs.Add(morph);
                    added++;
                }
            }
            return added;
        }

        /// <summary>
        /// Puts every clothes slot back as it was. The states are set first, then applied, so a slot
        /// the game ties to another (top and bottom, bra and shorts) can't change it on the way.
        /// </summary>
        public void Dress()
        {
            if (saved == null)
            {
                return;
            }
            var states = cha.fileStatus.clothesState;
            for (int i = 0; i < states.Length && i < saved.Length; i++)
            {
                states[i] = saved[i];
            }
            cha.UpdateClothesStateAll();
            for (int i = 0; i < states.Length && i < saved.Length; i++)
            {
                states[i] = saved[i];
            }
            saved = null;
        }

        /// <summary>A mesh as Unity skins it now, in the Character root's space.</summary>
        private Shape Read(CapturedMesh m)
        {
            var smr = (SkinnedMeshRenderer)m.Renderer;
            var baked = new Mesh();
            try
            {
                smr.BakeMesh(baked);
                // BakeMesh gives vertices in the renderer's space, without its scale.
                var t = smr.transform;
                var to = rig.RootInverse * Matrix4x4.TRS(t.position, t.rotation, Vector3.one);
                var positions = baked.vertices;
                var normals = baked.normals;
                for (int v = 0; v < positions.Length; v++)
                {
                    positions[v] = to.MultiplyPoint3x4(positions[v]);
                }
                for (int v = 0; v < normals.Length; v++)
                {
                    normals[v] = to.MultiplyVector(normals[v]);
                }
                return new Shape { Positions = positions, Normals = normals };
            }
            finally
            {
                Object.DestroyImmediate(baked);
            }
        }
    }
}
