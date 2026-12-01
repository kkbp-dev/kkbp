using KKBP.Exporter.Core.AdapterKit;
using Xunit;

namespace KKBP.Exporter.Core.Tests
{
    public class SkinWeightsTests
    {
        [Fact]
        public void Weights_adding_up_to_more_than_1_are_divided_by_their_total()
        {
            // The headmod's upper lip in issue 7: 0.807 + 0.211 = 1.018.
            var joints = new[] { 0, 1, 0, 0 };
            var weights = new[] { 0.807f, 0.211f, 0, 0 };

            Assert.Equal(1, SkinWeights.Normalize(joints, weights, 4, 2));
            Assert.Equal(0.807f / 1.018f, weights[0], 6);
            Assert.Equal(0.211f / 1.018f, weights[1], 6);
            Assert.Equal(1f, weights[0] + weights[1], 6);
            Assert.Equal(0f, weights[2]);
        }

        [Fact]
        public void Weights_adding_up_to_less_than_1_are_raised()
        {
            var joints = new[] { 0, 1, 0, 0 };
            var weights = new[] { 0.45f, 0.45f, 0, 0 };

            Assert.Equal(1, SkinWeights.Normalize(joints, weights, 4, 2));
            Assert.Equal(0.5f, weights[0], 6);
            Assert.Equal(0.5f, weights[1], 6);
        }

        [Fact]
        public void Weights_already_adding_up_to_1_are_left_alone()
        {
            var joints = new[] { 0, 1, 0, 0, 1, 0, 0, 0 };
            var weights = new[] { 0.25f, 0.75f, 0, 0, 1, 0, 0, 0 };
            var before = (float[])weights.Clone();

            Assert.Equal(0, SkinWeights.Normalize(joints, weights, 4, 2));
            Assert.Equal(before, weights);
        }

        [Fact]
        public void Only_the_weights_skinning_uses_count()
        {
            // Slot 2 names a bone the mesh hasn't got, and skinning skips it, so it stays as it is and
            // doesn't count towards the total.
            var joints = new[] { 0, 1, 7, 0 };
            var weights = new[] { 0.3f, 0.3f, 0.4f, 0 };

            Assert.Equal(1, SkinWeights.Normalize(joints, weights, 4, 2));
            Assert.Equal(0.5f, weights[0], 6);
            Assert.Equal(0.5f, weights[1], 6);
            Assert.Equal(0.4f, weights[2]);
        }

        [Fact]
        public void A_vertex_with_no_weight_is_left_alone()
        {
            var joints = new[] { 0, 0, 0, 0 };
            var weights = new[] { 0f, 0, 0, 0 };

            Assert.Equal(0, SkinWeights.Normalize(joints, weights, 4, 1));
            Assert.Equal(new[] { 0f, 0, 0, 0 }, weights);
        }
    }
}
