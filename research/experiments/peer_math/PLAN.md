# Peer-native successful state exposure: reversible transformation families
Registered before any policy training. Prediction: distinct ordinary learning
lineages acquire complementary ways to navigate the same finite mathematical
transition system, so peer states improve unassisted new-root performance over
both own states and a collection-budget-matched ordinary learner. Test two
new domains, not rerunning the original single-target sparse CNOT experiment:
GL(4,2) linear transformations and all 3-bit reversible truth-table permutations.
The task is to transform a given native representation to identity. No
reference solution or distance appears in policy input or reward. Terminal
binary reward only; legal 12 primitive moves, each involutive. Graph BFS
establishes all 20,160 and 40,320 states respectively and stratifies roots,
not training credit. GL4 hard roots distances 6--8; perm3 hard 5--7;
both moderate 2--4. Fixed 8 train and 8 holdout roots per distance, disjoint
simultaneous wire-relabeling canonical orbits (choose in descending distance,
seed 20261201). All roots same identity goal; this is new-start generalization,
not equivalence-class or larger-wire generalization. Evaluate 256 trajectories
per root from ordinary input and exact finite-horizon probability across
all non-training-orbit roots, distinguished by distance. Exact graph and
canonical split never influence state selection beyond initial task strata.

Four independent seeds42--45. 64-unit tanh MLP with raw positional onehot
inputs, categorical actions, batch/group-centered terminal REINFORCE with
Adam, lr .008, horizon24, 8 groups of32 rollouts per update, four groups
each from hard/moderate strata. Common ordinary phase 600 updates, clone
checkpoint including optimizer. Generate 256 independent ordinary source
episodes per training root of each common lineage (48 roots; 48 extra
ordinary updates to match collection padded count). Verify all successes
by scalar operation replay and retain exactly one uniformly chosen
nonterminal positive-depth snapshot. No source root held out, naturally
visited heldout intermediates are possible. For each learner root/depth
match own and union of other three peers by random downsampling to common
minimum; report count, unique states, overlap and support. Half groups
are offered restores (same root/depth/index draws for own and peer);
if no shared bank, fallback ordinary. Only new suffix actions train,
residual horizon 24 minus prefix depth; terminal verifier independently
replays prefix+suffix. Source actions or witness never supplied to learner.
900 post-fork updates in both reset arms, 948 ordinary root-only updates
in matched-cost control. Same unassisted evaluation for all, source
collection charged per member and reused by population, actual calls and
prefix moves reported; padded budget equal, active compute can differ.
Record common digest parity, full source trajectories, matched bank
hashes, final policy weights, heldout sampled successes, exact full graph
recurrence and native certificates. No additional seeds/scale for
significance. If baseline ceiling or peers cannot supply shared support,
diagnose rather than overclaim.

Pretraining-only feasibility correction: GL4 has only six depth-2 canonical
orbits, so 3 train and 3 test roots at depth2, 10+10 at depth3 and 11+11
at depth4 (still 24 moderate per split). All other strata retain 8+8.
Smoke failed during root-bank construction before any policy run; no
performance-based task tuning. User steering adds both own and peer
600-update reset→300-update ordinary specialization arms. Continue same
RNG stream across switch, persist checkpoint and exact/sample evaluation
for all five arms at update600 postfork and final. Persistent arms follow
same schedule with no source change; verify identical first600 fork digest
for matched persistent/switch versions. Ordinary's collection compensation
is applied in its final phase. No extra training beyond matched budget.
