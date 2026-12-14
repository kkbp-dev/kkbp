using System;
using System.Collections.Generic;

namespace KKBP.Exporter.Core.AdapterKit
{
    /// <summary>
    /// The pixel and geometry steps of baking a material's light and dark Texture Variants. The adapter
    /// renders the material with the game's own shader twice, lit from the front and from behind: once
    /// on a quad covering UV space, and, for shaders whose look depends on the mesh, once on the mesh
    /// flattened into UV space. These helpers combine the renders. Pixels are RGBA32, rows bottom up.
    /// </summary>
    public static class LightBake
    {
        /// <summary>
        /// Depths that keep overlapping UV islands of a flattened mesh apart. Islands are joined through
        /// shared triangles; an island whose UV bounds overlap an earlier island's goes one layer back.
        /// Returns one depth per vertex (0, -0.0001, -0.0002, …).
        /// </summary>
        public static float[] IslandDepths(int[] triangles, Vec2[] uvs)
        {
            int n = uvs.Length;
            var parent = new int[n];
            var minX = new float[n];
            var minY = new float[n];
            var maxX = new float[n];
            var maxY = new float[n];
            for (int i = 0; i < n; i++)
            {
                parent[i] = i;
                minX[i] = maxX[i] = uvs[i].X;
                minY[i] = maxY[i] = uvs[i].Y;
            }
            for (int t = 0; t + 2 < triangles.Length; t += 3)
            {
                int a = Find(parent, triangles[t]);
                foreach (int corner in new[] { triangles[t + 1], triangles[t + 2] })
                {
                    int b = Find(parent, corner);
                    if (a == b)
                    {
                        continue;
                    }
                    parent[b] = a;
                    minX[a] = Math.Min(minX[a], minX[b]);
                    minY[a] = Math.Min(minY[a], minY[b]);
                    maxX[a] = Math.Max(maxX[a], maxX[b]);
                    maxY[a] = Math.Max(maxY[a], maxY[b]);
                }
            }

            var layers = new List<List<int>>();
            var depthOf = new Dictionary<int, float>();
            var depths = new float[n];
            for (int i = 0; i < n; i++)
            {
                int island = Find(parent, i);
                float depth;
                if (!depthOf.TryGetValue(island, out depth))
                {
                    int layer = 0;
                    for (; layer < layers.Count; layer++)
                    {
                        if (!layers[layer].Exists(other => Overlap(other, island, minX, minY, maxX, maxY)))
                        {
                            break;
                        }
                    }
                    if (layer == layers.Count)
                    {
                        layers.Add(new List<int>());
                    }
                    layers[layer].Add(island);
                    depth = -0.0001f * layer;
                    depthOf[island] = depth;
                }
                depths[i] = depth;
            }
            return depths;
        }

        private static int Find(int[] parent, int i)
        {
            int root = i;
            while (parent[root] != root)
            {
                root = parent[root];
            }
            while (parent[i] != root)
            {
                int next = parent[i];
                parent[i] = root;
                i = next;
            }
            return root;
        }

        private static bool Overlap(int a, int b, float[] minX, float[] minY, float[] maxX, float[] maxY)
        {
            return !(minX[a] >= maxX[b] || maxX[a] <= minX[b] || minY[a] >= maxY[b] || maxY[a] <= minY[b]);
        }

        /// <summary>The side of a bake for a material with no texture to take its size from.</summary>
        public const int DefaultSide = 2048;

        /// <summary>The side of a body or face bake.</summary>
        public const int SkinSide = 4096;

        /// <summary>
        /// The width and height to bake a material's light and dark Variants at: its main texture's own,
        /// so the bake has one pixel for each texel and keeps the texture's shape. A main size of 0 means
        /// the material has no main texture. The body and the face (<paramref name="skin"/>) are always
        /// <see cref="SkinSide"/> square: they draw layers placed by other UV sets (SVS's pubic hair,
        /// KK's overlays), which are finer than the main texture (ADR 0044).
        /// </summary>
        public static void Size(int mainWidth, int mainHeight, bool skin, out int width, out int height)
        {
            if (skin)
            {
                width = height = SkinSide;
            }
            else if (mainWidth <= 0 || mainHeight <= 0)
            {
                width = height = DefaultSide;
            }
            else
            {
                width = mainWidth;
                height = mainHeight;
            }
        }

        /// <summary>
        /// Whether the flattened mesh of a material, covering <paramref name="tilesAcross"/> by
        /// <paramref name="tilesUp"/> UV tiles of <paramref name="width"/> by <paramref name="height"/>
        /// pixels each, fits one render no wider or taller than <paramref name="maxSide"/>, the GPU's
        /// largest texture. A mesh with UVs far outside 0–1 doesn't, and Unity then fails the render.
        /// </summary>
        public static bool MeshBakeFits(int width, int height, int tilesAcross, int tilesUp, int maxSide)
        {
            return (long)width * tilesAcross <= maxSide && (long)height * tilesUp <= maxSide;
        }

        /// <summary>
        /// Folds a render covering several UV tiles (UVs outside 0–1) onto one tile of
        /// <paramref name="width"/> by <paramref name="height"/> pixels, keeping the most opaque pixel
        /// at each point.
        /// </summary>
        public static byte[] Fold(byte[] pixels, int width, int height, int tilesAcross, int tilesUp)
        {
            if (tilesAcross == 1 && tilesUp == 1)
            {
                return pixels;
            }
            int rowLength = width * tilesAcross;
            var result = new byte[width * height * 4];
            for (int y = 0; y < height; y++)
            {
                for (int x = 0; x < width; x++)
                {
                    int dst = (y * width + x) * 4;
                    for (int ty = 0; ty < tilesUp && result[dst + 3] < 255; ty++)
                    {
                        for (int tx = 0; tx < tilesAcross && result[dst + 3] < 255; tx++)
                        {
                            int src = ((ty * height + y) * rowLength + tx * width + x) * 4;
                            if (pixels[src + 3] > result[dst + 3])
                            {
                                Array.Copy(pixels, src, result, dst, 4);
                            }
                        }
                    }
                }
            }
            return result;
        }

        /// <summary>Puts the fully opaque pixels of the mesh render over the quad render.</summary>
        public static void Overlay(byte[] quad, byte[] mesh)
        {
            if (quad.Length != mesh.Length)
            {
                throw new ArgumentException("Both renders must be the same size.");
            }
            for (int i = 0; i < quad.Length; i += 4)
            {
                if (mesh[i + 3] == 255)
                {
                    Array.Copy(mesh, i, quad, i, 4);
                }
            }
        }

        /// <summary>
        /// The pupil layer of an eye whose shader draws the eye white and the pupil together (SVS,
        /// ADR 0034), from four opaque renders with the same light: <paramref name="full"/>, the eye as the
        /// game draws it; <paramref name="white"/>, the eye white alone (the iris textures cleared); and
        /// <paramref name="onBlack"/> and <paramref name="onWhite"/>, the eye with the eye white's colours
        /// set to black and to white. The two last give the pupil's coverage: where the eye white is
        /// uncovered they differ by the lit white, found where <paramref name="onBlack"/> is black. The
        /// colour is then the one that, laid over <paramref name="white"/> with that coverage in linear
        /// light as Blender blends, gives back <paramref name="full"/>. Pixels are sRGB, RGBA32.
        /// </summary>
        public static byte[] Pupil(byte[] full, byte[] white, byte[] onBlack, byte[] onWhite)
        {
            int length = full.Length;
            if (white.Length != length || onBlack.Length != length || onWhite.Length != length)
            {
                throw new ArgumentException("All four renders must be the same size.");
            }
            var lit = new float[3];
            bool found = false;
            for (int i = 0; i < length; i += 4)
            {
                if (onBlack[i] == 0 && onBlack[i + 1] == 0 && onBlack[i + 2] == 0)
                {
                    found = true;
                    for (int c = 0; c < 3; c++)
                    {
                        lit[c] = Math.Max(lit[c], ToLinear[onWhite[i + c]]);
                    }
                }
            }
            if (!found)
            {
                throw new ArgumentException("The eye white is covered everywhere, so the pupil can't be told from it.");
            }
            var result = new byte[length];
            for (int i = 0; i < length; i += 4)
            {
                float uncovered = 0;
                int channels = 0;
                for (int c = 0; c < 3; c++)
                {
                    if (lit[c] > 0)
                    {
                        uncovered += (ToLinear[onWhite[i + c]] - ToLinear[onBlack[i + c]]) / lit[c];
                        channels++;
                    }
                }
                float alpha = channels > 0 ? 1 - Clamp(uncovered / channels) : 1;
                byte a = (byte)Math.Round(alpha * 255);
                result[i + 3] = a;
                for (int c = 0; c < 3; c++)
                {
                    result[i + c] = a == 0
                        ? white[i + c]
                        : FromLinear(Clamp((ToLinear[full[i + c]] - (1 - alpha) * ToLinear[white[i + c]]) / alpha));
                }
            }
            return result;
        }

        private static readonly float[] ToLinear = LinearTable();

        private static float[] LinearTable()
        {
            var table = new float[256];
            for (int i = 0; i < 256; i++)
            {
                double c = i / 255.0;
                table[i] = (float)(c <= 0.04045 ? c / 12.92 : Math.Pow((c + 0.055) / 1.055, 2.4));
            }
            return table;
        }

        private static byte FromLinear(float linear)
        {
            double c = linear <= 0.0031308 ? linear * 12.92 : 1.055 * Math.Pow(linear, 1 / 2.4) - 0.055;
            return (byte)Math.Round(Math.Max(0, Math.Min(1, c)) * 255);
        }

        private static float Clamp(float v)
        {
            return v < 0 ? 0 : v > 1 ? 1 : v;
        }

        /// <summary>
        /// Grows a mesh render's islands outwards by <paramref name="offset"/> pixels in eight directions,
        /// so texture filtering at island edges doesn't pick up the empty background. Nearly opaque pixels
        /// keep their own colour.
        /// </summary>
        public static byte[] Pad(byte[] pixels, int width, int height, int offset)
        {
            var result = new byte[pixels.Length];
            int[,] shifts = { { 1, 1 }, { 1, -1 }, { -1, -1 }, { -1, 1 }, { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } };
            for (int s = 0; s < 8; s++)
            {
                int dx = shifts[s, 0] * offset;
                int dy = shifts[s, 1] * offset;
                for (int y = 0; y < height; y++)
                {
                    int sy = y - dy;
                    if (sy < 0 || sy >= height)
                    {
                        continue;
                    }
                    for (int x = 0; x < width; x++)
                    {
                        int sx = x - dx;
                        if (sx < 0 || sx >= width)
                        {
                            continue;
                        }
                        int src = (sy * width + sx) * 4;
                        int dst = (y * width + x) * 4;
                        if (pixels[src + 3] > result[dst + 3])
                        {
                            Array.Copy(pixels, src, result, dst, 4);
                        }
                    }
                }
            }
            for (int i = 0; i < pixels.Length; i += 4)
            {
                if (pixels[i + 3] > 250)
                {
                    Array.Copy(pixels, i, result, i, 4);
                }
            }
            return result;
        }
    }
}
