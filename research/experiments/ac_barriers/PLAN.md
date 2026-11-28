# Registered native AC barrier experiment

Hypotheses:
1. Under identical primitive action and horizon budgets, certified required complexity
   excursions reduce success relative to matched endpoint pairs with no mandatory excursion;
   failures should be concentrated before the first required threshold crossing.
2. A nonterminal length cost further discourages required excursions; compare otherwise
   identical terminal-only and capped negative length return.
3. Blind branching from failed trajectories, with residual horizon and replayed prefix,
   can discover solutions not observed by ordinary root-only learning. A uniform branch
   never uses offline distance, minimax barrier or witness. It may harm root policy
   specialization, so evaluation always starts at root.
4. Coherent episode-level sampling of independent frozen policy lineages may expose useful
   sequences suppressed by per-step policy resampling. Compare same population, same
   primitive and inference call budgets, and report standalone policies.

Design: native 2025 AC' alphabet: right multiply either relator by either sign of the other
(4), conjugate either by either signed generator (8). Raw ordered freely reduced words.
No free cyclic quotient. Total length cap 9 initially, 10 if insufficient matched pairs;
enumerate identity component exactly. Mask illegal over-cap actions; retain legal self
loops. Offline exact bounded graph BFS and threshold connectivity certify shortest distance
and minimum possible maximum total length from source to target. No information from this
oracle goes to learning policy. Select pairs with equal shortest distance, source length,
goal and (if possible) legal degree, one with mandatory excursion, other without.
If none exist, report and use nearest matched strata, never silently redefine barrier.
Endpoint reachability, not AC conjecture/trivialization. Independent signed-generator
trivialization evaluation on training-disjoint starts if shared policy trained for identity
target; no claim of transfer when endpoint objective differs.

Use small shared-feature linear softmax terminal REINFORCE with group baseline over same
task and starting state, Adam, fixed paired seeds. Observation positional one-hots of both
words and goal plus interactions if needed, no oracle. Match primitive transition budget;
padded slots charged separately. Training branches use prefixes from failed episodes from
the same root, same residual horizon; verifier replays prefix+suffix. Evaluation root-only.
First diagnostic fixed policy uniform, and learned root-only with terminal reward; if all
zero record before scaling. Frozen policy mixture evaluated across independent seed policies.
All exact certificate paths and rewarded trajectories independently verified using raw
word operations. Distinguish search aggregation from learned capability. Any deviation
will be documented before running.

This is a small native-action surrogate, not reproduction of upstream PPO architecture,
nor proof of general mathematical learning. Baseline uses same supplied action interface,
reward and settings except registered independent length reward ablation.

## Task-bank correction before training

Caps 9 and 10 have no usable matched pairs with mandatory positive-length excursion
among moderate targets (their identity components below cap are connected, except
trivial orientation at length 2). Exact offline expansion cap 11 reveals 400 length-10
states outside the cap-10 identity component, all connected at cap 11. This is a
meaningful witnessed one-unit barrier. Use cap 11 from this point, select roots with
equal shortest distance, length, legal action count; common goal all signed-generator
trivials in the positive-determinant identity component. This is therefore ordinary
AC trivialization (restricted to cap 11), not an arbitrary endpoint diagnostic.
Additionally include matched moderate-length/distance starts for common competence.
Use deterministic generation-alphabet relabeling/relator symmetry lineage grouping
to avoid direct symmetry duplicates across train/test; report limitations of ancestry.
Use shared MLP and same-goal group-normalized REINFORCE; ordinary updates
with 32 candidates/group per root, 8 groups/update; horizon 64; 600 updates initial
common ordinary phase (if sufficient success), then 900 updates intervention.
Run independent paired seeds; branch arm uses half root starts and half uniform
failed-rollout snapshot starts within each update (no oracle); ordinary/shaped only
root. Branch updates only credit suffix (but reward verified complete prefix + suffix).
Track held-out root score on easy, barrier, matched control separately.
Coherent mixture and stepwise mixture are inference-only diagnostics on final
independent lineages; compare to individual policy, count actual calls.

All 400 length-10 barrier roots are one family under cyclic reduction/rotation plus
signed relabeling and relator exchange. Retain conjugations/cyclic rotations as
meaningful primitive actions and deduplicate only signed generator maps and
relator inversion/exchange: 13 groups, 9 paired groups train / 4 test. This is
held-out presentation robustness within one family, NOT genuinely disjoint
mathematical-family transfer. The graph proof is for the full primitive graph
under total cap, with all signed-generator trivial orientations in the identity
component as goal set. 20 moderate train/10 test canonical starts.

## Offline numerical uniform-path audit (registered while learning job runs)

Question: do certified barriers merely change reachability, or also make exact
uniform-policy terminal discovery substantially rarer despite matched shortest
distance/degree? Compute finite-horizon hitting probability by dynamic programming
over full cap-11 graph for horizons 16,32,64,128. This is a floating-point numerical
evaluation of the exact finite-graph recurrence, not a rollout estimate. Also
compute probability of reaching the cap-10 solvable component (escape) for
barrier roots and count distinct shortest action sequences. No training data
or policy access to results, no additional cluster allocation.

## Independent checkpoint audit (registered after initial result)

The apparent branch advantage on held-out barriers is concentrated at seed 45,
one root (ordinary 4/256, branch 235/256). Question: is that root-level behavior
stable under a fresh sampling seed and model reload, or merely evaluation noise?
Rebuild graph and verify exact hash; independently replay stored wins and fails
from each rollout record. Evaluate frozen reloaded policies at a fresh seed
on all held-out roots. This is a diagnostic of the observed localization, not
more training runs for significance.

## Mechanistic audit of localized branch result

Seed45/root340520 fresh replay reproduces the large branch advantage.
Question: did the final branch policy increase the probability of entering
the low-cap connected component, improve downstream continuation, or both?
Numerically evaluate exact finite-horizon Markov hitting probabilities
under frozen weights, decompose successful probability by first low-component
entry, inspect policy probabilities at the original root and sampled route
diversity. No retraining or new selection. The reservoir snapshots themselves
were not persisted, so this cannot causally attribute the observed route to
specific historical restores.
