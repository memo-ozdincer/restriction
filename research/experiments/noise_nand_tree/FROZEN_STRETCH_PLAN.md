# Frozen NAND stretch evaluation (registered before running)

The completed paired treatment panel shows a substantial noise-.3 advantage
on balanced full binary depth8 compared with ordinary continuation from
identical depth3-competent checkpoints. This suggests a reusable two-child
recursive composition procedure, not only a linear carry-propagation effect.
The discriminator: does the effect survive much deeper/wider regular trees
and novel irregular tree shapes under the same native rule?

Freeze all 16 final policies, all seed/mode combinations. No tuning,
selection, training, or changes to weights. Use independent deterministic
banks of 32 class-balanced full depth10 (2047 nodes) and depth12 (8191
nodes) trees, and 64 class-balanced randomly generated irregular trees
with 64 leaves and another 64 with 256 leaves. Irregular shapes generated
recursively by a uniform random left subtree leaf count 1..L-1 (not
uniform over Catalan shapes); each tree is independently shaped, leaves
at heterogeneous depths, reject entirely regular trees. For both regular
and irregular families choose root target class uniformly with exactly
half 0/1 and sample independent uniform leaf inputs conditional on that
class via rejection. Labels must agree with independent recursive NAND
expression evaluation, not the model's recurrence. Input is the same
raw leaf/operator features and child connectivity as training. Evaluate
at 2D+2 and 4D+4 ticks, where D is actual max depth of each shape, and at
native6 as a locality diagnostic only. Identical inference budgets per
board across all policies; never select best tick. Record expected root
probability, independently sampled and greedy terminal correctness,
shape/label bank hashes, exact source policy hashes and arithmetic costs.
Depth12 larger batches are chunked to bound memory. No claim of unbounded
algorithmic correctness from finite boards; this is a post-result frozen
extension, not new independent training seeds.
