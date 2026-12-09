using System;

namespace KKBP.Exporter.Core.AdapterKit
{
    /// <summary>
    /// How far the game opens the eyes when they look straight ahead (ADR 0066). Every frame the face
    /// controller (FaceBlendShape) replaces the eyes' maximum open rate with a corrected one that lowers
    /// the lids as the eyes look down or to the side, and the eyes' blend shapes use that. An eye's
    /// horizontal look rate maps its angle onto its bending range, and when that range is lopsided an eye
    /// looking straight ahead still has a rate, so the lids sit lower than the maximum even then.
    /// </summary>
    public static class LookCorrection
    {
        /// <summary>
        /// The corrected maximum open rate, as FaceBlendShape works it out from the look rates
        /// (vertical: up is positive; horizontal: the first eye's) and its three corrections.
        /// </summary>
        public static float CorrectedOpenMax(float openMax, float up, float down, float side, float vRate, float hRate)
        {
            float top = Math.Min(1f - up, openMax);
            float c = vRate > 0f ? LerpAccel(up, vRate) : -LerpAccel(down, -vRate);
            c -= LerpAccel(side, Math.Abs(hRate));
            c = Math.Max(-Math.Max(down, side), Math.Min(up, c));
            return top + c * openMax;
        }

        /// <summary>
        /// An eye's horizontal look rate at angle 0, from its bending range in degrees: 0 when the range
        /// is even about straight ahead. The right eye's range is mirrored.
        /// </summary>
        public static float StraightHRate(float minBending, float maxBending, bool right)
        {
            float t = right ? InverseLerp(-maxBending, -minBending, 0f) : InverseLerp(minBending, maxBending, 0f);
            return -1f + 2f * t;
        }

        // The game's MathfEx.LerpAccel from 0: Mathf.Lerp(0, to, Mathf.Sqrt(t)), t clamped to 0..1.
        private static float LerpAccel(float to, float t)
        {
            return to * (float)Math.Sqrt(Math.Max(0f, Math.Min(1f, t)));
        }

        // Unity's Mathf.InverseLerp.
        private static float InverseLerp(float a, float b, float value)
        {
            return a != b ? Math.Max(0f, Math.Min(1f, (value - a) / (b - a))) : 0f;
        }
    }
}
