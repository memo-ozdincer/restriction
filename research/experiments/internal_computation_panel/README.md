# Internal computation and experience panel

Registered before training. User requests implementations of the
[Alchemy/Sokoban-inspired proposals](../../INTERNAL_COMPUTATION_EXPOSURE_2026-11-27.md)
and access to Trillium CPU. These are deliberately cheap mechanism models,
not reproductions of the published Alchemy/Sokoban systems. Do not claim
that a positive toy result establishes learned bidirectional planning,
mathematical abstraction, or LLM RLVR generalization.

## Discriminating hypotheses

- Computation-duration variability, hidden-state exploration and interrupted
  deliberation may teach more generalizable internal computations than
  identical fixed-budget ordinary learning. Evaluate at common native
  inference depth, then distinguish extra inference compute.
- Transparent object identity can help an ordinary policy link observations
  across experiences; this is interface engineering. Reusing shared
  experience prefixes may independently teach exploitation of information
  already available. Cross representation and branching rather than
  attributing all gains to exploration.
- Generic model-owned parallel scratch computation may learn different
  strategies from serial computation without role assignments. Compare
  learned routing with random routing and serial controls at fixed actual
  shared updates and external actions. This is a computational architecture
  change, not simply a reset intervention.

Decision: determine which mechanisms show independent held-out benefits
at matched costs and which do not; only a mechanism-specific result
justifies subsequent investigation on richer environments. Never claim
success from an assisted-only or easier in-distribution score.

## Assigned implementations

- internal_compute_puzzle — local recurrent geometric/graph puzzle with
  fixed and variable ticks, hidden perturbation, interruption, controls.
- internal_history_alchemy — small hidden permutation task, identity
  versus slot interface and unbiased history branching.
- internal_latent_branch — small graph reasoning task, generic latent
  workspaces versus matched serial and random routing.

Each uses isolated paths, independent unit tests and smoke runs, immutable
train/eval split, no process reward or oracle-provided solution at training.
Report practical approximations (e.g. graph puzzle not full Sokoban).

## Scheduler preparation

Verified SSH alias trillium-cpu reaches tri-login04 as memoozd; login shell
required for Slurm. Valid accounts def-aspuru, def-rgrosse, def-zhijing,
rrg-aspuru; prefer def-zhijing. Debug 1h maximum, 192 physical CPUs per node.
scipy-stack/2026a has NumPy/SciPy, torch not installed. No user jobs in
queue at initial check. Stage only explicit source snapshots after local
tests, verify hashes, avoid duplicate jobs. Results to be appended.

## Submission

Job 2963472, def-zhijing/debug, one 192-core node, 25-minute wall limit.
Source snapshot 2ef75bc; all sixteen staged source hashes verified on
remote. Directory /scratch/memoozd/rrl/internal-computation-panel-20261128-2ef75bc.
76 registered runs (44 recurrent corridor, 16 history, 16 latent branching).
All 19 local tests passed. The latent workspace design was revised after
independent review: matched stochastic updates now allow distinct equal-depth
latent trajectories, plus pre-switch fork comparisons.

## Completed first panel

Job 2963472 completed exit 0 in 27s on tri1119, 192 CPUs. All 76 run
records retrieved; remote artifact SHA256 verified including policies.
Re-evaluation of retrieved weights on local Mac independently replayed
660 corridor panels (6/12/18 ticks, all 5 geometry splits and 44 runs),
32 history panels and 288 latent-workspace panels. No discrepancies
in sampled success counts; corridor max exact probability discrepancy
1.52e-7 across Apple/AMD. See replay.py/replay.json. Remote common-fork
and budget audits passed. Archived 3.3 MB compact results and logs.

### 1. Computation-depth extrapolation

Mean exact success probability (%) across four paired seeds; all
evaluation noise-free; slash separates 6/12/18 inference ticks.
All training arms have exactly 691,200 active and 1,152,000 padded
recurrent ticks per run. Ordinary common prefix 100 updates, 600 total,
switch arms restore ordinary at 400.

| Arm | Familiar | Longer | More junctions | Very long (diagnostic) |
|---|---|---|---|---|
| Ordinary | 99.9/87.4/73.4 | 84.7/75.1/61.7 | 93.3/55.9/42.9 | 41.2/37.8/36.1 |
| Hidden noise | 99.9/91.8/91.2 | 84.1/92.7/92.5 | 89.2/79.0/73.1 | 42.8/51.9/59.6 |
| Hidden noise → ordinary | 100/91.2/82.2 | 86.6/71.0/62.1 | 92.8/56.4/48.6 | 41.7/42.8/39.6 |
| Variable depth | 99.9/99.8/94.1 | 77.1/80.7/79.8 | 79.0/73.1/66.9 | 38.8/42.5/44.8 |
| Variable → ordinary | 99.7/97.1/85.3 | 72.6/63.7/66.2 | 78.7/54.1/45.8 | 36.0/38.1/36.6 |
| Logit noise | 99.9/92.1/78.8 | 79.8/70.8/69.3 | 87.8/55.0/41.9 | 38.8/40.2/36.9 |
| Logit noise → ordinary | 99.9/94.3/86.5 | 76.7/85.2/87.5 | 87.0/75.5/61.5 | 37.9/39.8/40.6 |
| Interruption | 99.9/83.4/79.1 | 81.0/65.9/59.1 | 88.7/52.4/48.4 | 40.1/37.0/35.4 |
| Interruption → ordinary | 100/91.5/83.7 | 76.3/78.3/73.2 | 87.0/63.4/52.4 | 37.0/39.8/39.7 |
| Dropout | 100/84.4/80.4 | 85.7/75.4/68.7 | 92.9/65.1/55.7 | 41.9/37.5/37.7 |
| Dropout → ordinary | 100/92.4/84.0 | 77.3/79.3/71.6 | 86.7/63.0/48.0 | 37.5/40.7/40.9 |

Main surprising result: hidden-state noise at training, removed entirely
at evaluation, causes the learned computation to work better when run
for more ticks than it was trained on. Longer at 18 ticks per seed:
ordinary [41.3,65.8,70.0,69.7], noise [98.7,100,100,71.4].
More-junctions 18-tick all four paired seeds also improve.
The primary native six-tick objective is NOT improved; variable-depth
training similarly helps extrapolation but harms native longer/deeper.
Noise gains substantially disappear after normal specialization. Logit
noise switch also helps longer extrapolation, so generic perturbation
and training path matter; hidden vs logit noise not exactly matched in
effective magnitude. No proof of an alternative planning algorithm.
Longest split physically outside six-tick receptive field; use only
larger-tick diagnostic. All four seed curves plotted in
[compute-depth plot](compute_depth_extrapolation.png), shading ranges.

Mechanistic lead: seed42 hidden-noise goal sensitivity at distance10
is 4.33 RMS at 18 ticks vs ordinary ~1.36e-5; extending learned computation
for fresh goals gives first-branch correctness 98.9% vs 50.0%, but
changing goal after six ticks gives 0.4% vs 50.0% in ordinary. Other
noise seeds less dramatic. This is a persistence/revisability tradeoff,
not generalizable proof of backtracking (the puzzle itself only allows
irreversible branch commitments). Motivates a targeted replanning test
rather than more replication of the same outcome.

### 2. History and stable-identity encoding

Four paired seeds per arm, mean score (%) on eight-trial episodes:

| Arm | Fresh training chemistries | Held-out chemistries | Held-out late trials |
|---|---:|---:|---:|
| Slot / independent | 26.3 | 22.6 | 23.1 |
| Slot / branched | 26.8 | 22.5 | 22.9 |
| Identity / independent | 42.8 | 18.0 | 20.3 |
| Identity / branched | 43.8 | 20.5 | 22.9 |

Random-action reference 25%; history-lookup reference 76.4% heldout.
All arms fail to learn a sufficiently general interpretation of history.
Identity makes memorization of the 16 training permutations easier;
heldout eight permutations are a different prior. Identity branching
improves late heldout by ~2.6 points but still below chance overall.
Identity heads much better on previously observed targets (45–48%)
and terrible on unobserved (2–5%), suggests learning a lookup-like
subskill combined with strongly biased prior. Need separate diagnostic
of prior and factual mapping before attributing to actual memory.
Branching replaces 288 independent action proposals per update with
prefix replays; matched forward/backward and replay slots, not equal fresh
information. This is a toy hidden permutation, not real Alchemy.

### 3. Model-owned workspaces

Noise-free evaluation, mean sampled percentage across four seeds.
All arms had matched independent stochastic internal updates in training
to allow distinct computational trajectories. Learned-switch native
mode is serial after 60% transition.

| Arm | Native 4 ticks length 1–3 | Native 4 ticks length 4–5 | Forced serial 4 ticks length 4–5 | Native 8 ticks length 4–5 |
|---|---:|---:|---:|---:|
| Serial | 100.0 | 82.8 | 82.8 | 71.7 |
| Random routing | 82.6 | 56.2 | 78.0 | 73.8 |
| Learned routing | 87.2 | 72.1 | 72.9 | 69.4 |
| Learned → serial | 87.7 | 78.1 | 78.1 | 77.6 |

No clear advantage of workspaces at matched native compute. Longer
6–7 paths have locality limits at four ticks; learned-switch shows
66.2% at eight clean ticks vs serial 52.6%, but native competence
degraded and seed heterogeneity high. Do not infer an acquired novel
algorithm. Common learned/switch pre-fork checkpoint hashes match.
Architecture differs in effective memory, and generic routing consumes
learning capacity. Good negative diagnostic rather than a reason to
scale indiscriminately.

#### Post-hoc Alchemy audit: accidental prior shortcut

Independent agent analysis of retrieved policies found the 16/8 split
had complementary marginal label/outcome biases. The best memoryless
training prior scores 34.375% train but 6.25% heldout; identity-only
learner's actual no-history action probabilities yield 34.33%/6.33%,
almost exactly this shortcut. Identity branching 33.20/8.60, slot
independent 26.82/21.35, slot branch 27.18/20.65. Single-event
counterfactual outcome matching increases choice of the observed
identity by +11.8/13.0 points (independent/branch); slot +0.1/-0.3.
Thus identity policies did acquire some conditional evidence use,
but converged to an accidental training prior. They also sample
far fewer distinct labels (independent mean 2.10 train/1.83 heldout,
branch 2.27/2.20). This confounds the small branch benefit and motivates
a new even/odd permutation split with matched unary/pair marginals,
not a repeat intended to establish significance. Retain initial
results transparently rather than discard the failure.
