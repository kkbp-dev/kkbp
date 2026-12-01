namespace KKBP.Exporter.Core.AdapterKit
{
    /// <summary>
    /// Makes each vertex's skin weights add up to 1 before the adapters skin with them (ADR 0062). Unity
    /// divides by the total when it skins, so a mod mesh whose weights add up to a little more or less
    /// than 1 looks right in the game; skinned without dividing, a vertex 1.4 m up with weights adding up
    /// to 1.018 lands 26 mm too high (a headmod's upper lip, issue 7). Only the weights that skinning uses
    /// count: above 0, on a bone the mesh has.
    /// </summary>
    public static class SkinWeights
    {
        /// <summary>A total this close to 1 is left as it is, in case rounding put it there.</summary>
        public const float Tolerance = 1e-6f;

        /// <summary>
        /// Divides, in place, each vertex's weights by their total. `joints` and `weights` give each vertex
        /// `influences` slots; `bones` is how many bones the mesh has. A vertex with no weight is left as it
        /// is. Returns how many vertices changed.
        /// </summary>
        public static int Normalize(int[] joints, float[] weights, int influences, int bones)
        {
            if (joints == null || weights == null || influences <= 0)
            {
                return 0;
            }
            int changed = 0;
            int count = weights.Length / influences;
            for (int v = 0; v < count; v++)
            {
                float total = 0;
                for (int s = v * influences; s < (v + 1) * influences; s++)
                {
                    if (Used(joints[s], weights[s], bones))
                    {
                        total += weights[s];
                    }
                }
                if (total <= 0 || System.Math.Abs(total - 1) <= Tolerance)
                {
                    continue;
                }
                for (int s = v * influences; s < (v + 1) * influences; s++)
                {
                    if (Used(joints[s], weights[s], bones))
                    {
                        weights[s] /= total;
                    }
                }
                changed++;
            }
            return changed;
        }

        private static bool Used(int joint, float weight, int bones)
        {
            return weight > 0 && joint >= 0 && joint < bones;
        }
    }
}
