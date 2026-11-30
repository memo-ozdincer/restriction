# NAND expression tree evaluation

Registered before any training. The symbolic permutation chain task has
failed ordinary qualification; rather than infer a universal algorithmic
limitation, use a separate inductive structure: binary branching expression
trees. Hypothesis: stochastic internal computation may learn reusable
nonlinear composition from a small ordinary-competent tree evaluator,
then extrapolate to larger depths and different tree shapes. Input is raw
leaf bits and a NAND token; learned recurrence reads sum of child embeddings
(commutative structural bias, not NAND semantics). The model predicts root
bit. Terminal exact reward only, no intermediate node labels or solver
advice. The graph itself is visible. Train independently generated balanced
root labels on full binary depth1–3 trees, six shared recurrent ticks;
ordinary curriculum max depth1→3 every300 updates, then through update1800.
Four ordinary seeds; qualify at >=80% on fresh depth3 at native six ticks.
Only if qualified compare continuation fixed / hidden post-tanh Gaussian .1
and .3 / calibrated .3 final margin noise with identical model, task stream,
optimizer, terminal verifier, forward+backward node-tick budget. Evaluate
clean at fixed 6 ticks and depth-dependent >=2*depth ticks on fresh full
binary depths1–8 and skew trees depths3,8,16,32, stress shape held-out.
The shared recurrence makes algorithmic extrapolation possible; no guarantee.
Report every qualification, held-out expected success and sampled counts,
not simply best-inference tick. Skew is structural transfer not pure length.

## Qualification: ordinary baseline both learns and exhibits a gap

Four seeds (42–45) all reach ~100% on native depth3 and near-perfect
on structurally novel skew depth32 at 66 ticks; this is substantive
ordinary terminal-only compositional learning, and there is no room for
an improvement claim on skew trees. In contrast, at full branching depth8
(511 total nodes, 256 leaves), 18 matched inference ticks, seed-level
expected accuracies [~100,53.9,96.1,53.1]%. Depth6 [100,87.5,100,55.5]%.
Thus branch-width/recursive-depth extrapolation, not simple chain distance,
is the primary novel hypothesis: can noise prevent computation collapse
in balanced trees whose same local NAND operation must combine recursively?
Register treatment arms now unchanged from above, four paired seeds,
1800 ordinary common updates then 1200 additional updates, 16 final runs.
The qualification outcomes are not noise treatment selection. Use final
full-depth6/8 clean matched ticks as primary, skew transfer and native
retention as controls. One finite held-out bank per depth (128 samples) per
seed, paired; results exploratory, not population-level proof.
