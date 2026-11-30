# Verified failed-trajectory revival: cross-puzzle selection and credit

Registered before running. Source baseline is the existing peer_puzzles
terminal-only small-MLP learner, with unchanged native graph, task banks,
policy, optimizer, group advantages, horizon and paired seeds. Earlier
successful-state exposure had a consistent gain in sliding but little or
none in Sokoban/Hanoi. The AC full-prefix→ordinary result suggests failed
prefixes can become useful experience once a fresh terminal rollout
verifies them, but selecting arbitrary revival points can waste the
limited horizon on deadlocks or already-mastered suffixes.

Hypothesis: native, outcome-adaptive choice of previously failed-state
revivals improves the supply of *mixed-reward groups* compared with uniform
choice; verified retrospective prefix credit plus ordinary specialization
converts these newly accessible computations into unaided competence.
Evaluate two complementary domains using peer_puzzles' same task banks:
2×3 sliding and two-box Sokoban. Not PPO or mathematical-family transfer.

Archive one uniformly sampled positive-depth nonterminal point in each
failed **root** rollout during common and intervention training, with its
exact root prefix, keyed by (root,depth,state). A per-root reservoir of up
to 256 distinct keys retains diversity; duplicate visits don't erase prior
rescue counts. No successful suffix, distance, deadlock label or policy
value enters selection. Never archive a completed root or a terminal state.
Snapshots already naturally encountered as intermediate states are allowed,
not supplied as labels. Revival uses unchanged goal and residual H-depth.

Depth selected uniformly over available depths in both uniform/adaptive
arms. For same root/depth select uniformly or with 25% uniform exploration
and 75% maximize posterior p(1-p), with p=(1+discounted wins)/(2+discounted
count), discount .8 per 100 updates, untested-point score zero, ties random.
Counts are updated only from actual verifier outcomes
at that selected point; pulls remain noisy/nonstationary. No oracle or
reward for novelty, distance, or partial success. No extra probes, no
repair model. This is experimental outcome-adaptive allocation, not an
unchanged expected training objective. The actual selected depth can
differ because training histories differ. Track zero/all/mixed groups,
rescue hits, prefix tokens, distinct repaired keys, revisits and chosen depth.

Four seeds 42–45. Common 600 ordinary updates, 900 continuations. Group
size32 ×8 groups, first four eligible groups may choose archived points;
other groups always root starts. Arms: ordinary; uniform suffix→ordinary;
uniform norm-matched full-prefix→ordinary; adaptive suffix→ordinary;
adaptive norm full-prefix→ordinary; adaptive full-prefix persistent.
For switch arms 600 exposure +300 root-only ordinary, fixed before results.
Branch full-prefix adds only positive prior prefix-token likelihood score
for freshly verified successful trajectories, weighted by positive group
advantage at suffix time zero. Off-policy self-imitation, not unbiased PG;
combine with original suffix gradient and match its L2 norm. If suffix
gradient norm is zero, skip as originally; do not assign credit to an
unverified outcome. Full root replay using independent checker validates
all successes. All interventions have identical padded proposal slots,
root selection and native residual horizon, count active proposals and
extra prefix gradient tokens separately. Ordinary common and continuation
must reproduce unmodified baseline (apart from prior peer source+extra
budget; no external source rollout included here).

Evaluate exact unassisted horizon success on all held-out roots, same/deep
strata and training roots, report per-seed and paired differences. Primary
comparison adaptive full-prefix switch vs uniform full-prefix switch;
secondary adaptive suffix and persistence isolate credit and specialization.
Archive point outcomes and replay witness examples; independent verifier
replays output certificates and checks frozen recurrence. No extra scaling
unless a surprising result supplies a distinct scientific question.

Prior-art distinction (council literature search): [Rollout Pass-Rate
Control](https://arxiv.org/html/2605.05112v3) already targets intermediate
pass rates, masks supplied prefixes, and uses unsuccessful prefixes as
handicaps on easy groups. We do not claim novelty of mixed-rate selection.
This panel tests persistent reuse of genuinely failed native experience,
retrospective credit only after independently verified full success,
and removal of assistance; compare masking/suffix-only as direct control.

Padded per seed/arm continuation budgets: sliding 7,372,800, Sokoban
9,216,000; shared 600-update ordinary common phase 4,915,200 / 6,144,000.
No extra source acquisition beyond failed native rollouts in the shared
ordinary phase and root-only groups. Worker code uses original peer_puzzles
MLP and exact baseline schedule. Each archived prefix independently replays
on insertion; all positive native path updates independently replay.
