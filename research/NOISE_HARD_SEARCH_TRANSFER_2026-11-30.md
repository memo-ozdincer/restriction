# Does noise-induced compositional execution transfer to hard mathematical search?

## Scope and criteria

The previous strong results learn to execute a supplied computational
graph, with exact terminal rewards and no intermediate supervision.
This cycle asks whether the same training intervention improves
*discovery* of actions or mathematical objects, particularly targets
where the repository's existing learned policies fail. Existing exact
search or an analytic construction may still solve a particular target;
we distinguish failures of learned methods, failures of explicitly
budgeted classical comparators, and open mathematical problems. No
claim that these tasks are unsolvable by existing work in general.

Four parallel strands plus a variable-size mathematical construction
extension. All preserve a native exact verifier, ordinary/noisy arms,
fixed budgets, and no supplied answer or intermediate action labels.
The tree-polynomial panel also explicitly includes alternate dense
terminal objectives to distinguish reward starvation from shape of
the accessible score landscape. Scaling audits distinguish an actual
larger problem from extra recurrence ticks or relaxed action budget.

## Andrews–Curtis: exact learned-policy barrier transfer

[Primary](experiments/noise_ac_recurrent/RESULTS.md) ·
[Warm-start](experiments/noise_ac_recurrent/WARM_RESULTS.md) ·
[Frozen scaling](experiments/noise_ac_recurrent/WARM_SCALE_RESULTS.md).

Recurrent action policy from scratch generally underperforms the older
MLP. Initial exact heldout nonrepresentative barrier H64: ordinary
0.30%, noise .1 2.24%, .3 2.37%; only two of four prefixes qualified.
Native moderate 44–50%, prior MLP substantially stronger. This is not
a fair claim of improvement over the original policy.

Therefore restore all four archived final ordinary MLP seed policies
exactly by embedding their weights in a recurrent model with zero
recurrent matrix. Bitwise policy-probability equality over all 350,356
cap11 states verified. Fresh identical Adam states; ordinary recurrent,
noise .1/.3 and one-tick MLP ordinary continuations, 900 updates.
Native training moderate competence remains 87–90%.

| Exact heldout nonrepresentative barrier | Frozen | Recurrent ordinary | Noise .1 | Noise .3 | MLP ordinary |
|---|---:|---:|---:|---:|---:|
| H64, 3 internal ticks | 14.99% | 14.15% | 16.13% | 15.39% | 15.46% |
| H128 | 15.75% | 14.94% | 17.23% | 16.74% | 15.92% |

The noise gain is modest, and prior adaptive failed-trajectory revival
(25.91%) is stronger in this family, though a different intervention.
Increasing recurrence ticks does not produce NAND-like improvement:
noise .1 H64 16.13% at3→15.45% at12; noise .3 15.39→13.19%.
Randomized hidden initialization on the first decision changes little.

Same encoder, newly expanded cap12 legal graph (577188 states,
1440 certified new barriers, 45 symmetry groups, 16 matched pairs).
No new training: H64 frozen .062%, recurrent ordinary .010%, noise
.1 .002%, noise .3 .010%, MLP .015%; H128 all ≤.18%.
No size/cap transfer. Cap11/12 finite exact graph search can solve
certified cases; this study concerns learned strategy generalization.

## Exact tree-independence-polynomial counterexample discovery

[Full results](experiments/noise_tree_polynomial/RESULTS.md).
Known feasible n26/i13 and n56/i28 targets with prior learned generation
failures. Exact terminal verifier copied verbatim, recurrent Prüfer
generator, 40 runs on raw and normalized terminal margin (separate
objectives) and binary correctness n26. No witness or local search.

5,242,880 training verifier calls and 163,840 final independent
stochastic proposals, **zero verified counterexamples in every arm**.
Binary arm has no nonzero groups, but all raw groups and numerous
normalized groups have nonzero terminal learning signal. Dense score
signal does not turn into genuine discovery. Normalized n26 collapses
to ~29–30 distinct unlabelled graphs per 4096 proposals with or without
noise; raw remains diverse, but fails. Prior search-assisted CEM/local
optimization did find rare positives, so lack of feasibility is not a
defense. Fixed-size policy does not demonstrate cross-size scaling.

## Variable-size mathematical graph construction

[Results](experiments/noise_parametric_graph_family/RESULTS.md) ·
[Exact settling audit](experiments/noise_parametric_graph_family/TIMING_RESULTS.md).
Generate triangle-free non-bipartite graphs of n vertices with minimum
degree >=2n/5; an analytic family exists, but prior autonomous program
and direct edge learners failed beyond n5. Generic shared coordinate/
incident-edge recurrent policy, no supplied family construction. Four
paired seeds, n5 only or n5→mixed n5/10/15 training, 16 endpoints.
6,144,000 terminal exact training checks.

| Schedule | Clean native n5 exact probability t6 | Noise n5 t6 | Noise n5 t12 | Noise n5 t128 |
|---|---:|---:|---:|---:|
| n5 only | ~75.27% | 74.99% | 99.86% | 99.81% |
| mixed | ~75.27% | 0.18% | 99.94% | 74.97% |

Probabilities calculated by exhaustive enumeration of all 1024 possible
five-vertex edge sets (12 valid). One mixed-noise seed relapses at long
time; small-only noisy all four persist. This *does* reproduce some
native inference-settling behavior.

It does not produce size transfer. All n>=10 frozen stochastic proposals
(86,016) and all deterministic outputs at every tick through128 fail.
Mixed n10/n15 training obtains zero successes in 409600 proposals per
mode, so no larger-task learning signal. The known analytic solution
is not supplied or used in training. A clear separation between native
settling/generalization of representation and mathematical discovery.

## Rare ten-gate reversible synthesis

[Results](experiments/noise_rare_reversible/RESULTS.md).
Existing certified four-wire target with 39 optimal paths, random
root success 3.46e-14. Exact offline shortest-path certificate
required millions of states; existing linear RL and near-goal
exposure failed despite millions of local positive rewards. New
stationary per-action recurrent policy from identical common
goal4 exposure prefix, factorial .3 noise in subsequent goal-local
phase and/or root-only specialization, plus direct root arm. Twenty
runs, each 640000 proposals.

| Arm | Goal4 success at switch | Goal8 at endpoint | Exact ten-gate root training hits |
|---|---:|---:|---:|
| Ordinary exposure→root | 78.61% | 52.34% | 0 |
| Noisy exposure→root | 80.76% | 54.39% | 0 |
| Ordinary exposure→noisy root | 78.61% | 52.34% | 0 |
| Noisy exposure→noisy root | 80.76% | 54.39% | 0 |
| Root only | 0.29% | 0.39% | 0 |

Every root-specialization branch has zero positive reward; clean/noisy
root phases from identical exposure weights/optimizer end bitwise
identical. Exact heldout probability after exposure lies many orders
below untrained policy even under noise. At up to24 inner ticks,
noise-exposure maximum root probability 3.19e-18 vs root-only ~4.88e-14.
Heldout radius8 3→24 inner ticks ordinary56.5→43.3%, noise56.8→47.1%.
Random initial-state perturbations reduce radius8 success at3 ticks
(ordinary579→470/1024, noise582→485/1024).

Relaxing the action budget is different: at H64, inner3, ordinary
366/4096 root wins vs noise440/4096, concentrated in two noisy seeds.
Shortest found paths 17 vs15 gates at this setting; noise finds14
at inner12. No ten-gate solutions. Longer action time can rescue
some searches, unlike extra internal ticks; relaxed target is not
a success on the original optimum.
