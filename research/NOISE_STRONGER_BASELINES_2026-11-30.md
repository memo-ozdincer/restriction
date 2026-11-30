# Stronger baselines: architecture, stability objectives, and combinatorial search

## Question

Does internal noise induce computational abstractions that remain difficult
for reasonable architectural and training alternatives, or mostly compensate
for our original tanh recurrence? Compare controlled modern/gated/discrete
processors, explicit regularizers on identical competent checkpoints, real
NP-hard optimization without a supplied solution DAG, standard PyTorch
attention, and the authors' published DNAR implementation. Do not conflate
terminal-reward computation with supervised imitation of intermediate steps,
or exact execution of supplied circuits with algorithm discovery.

## Literature verified before experiments

- [Rodionov & Prokhorenkova, ICML 2025: Discrete Neural Algorithmic Reasoning](https://proceedings.mlr.press/v267/rodionov25a.html). The paper uses
  predefined discrete states and supervision of state transitions, with
  exact generalization guarantees for its learned algorithms.
  [Official implementation](https://github.com/yandex-research/dnar) pinned
  to 12f3f0bd0a70568386e43b2d841422f28ed53698 and vendored unmodified.
- [Rodionov & Prokhorenkova, NeurIPS 2023](https://proceedings.neurips.cc/paper_files/paper/2023/hash/a2370db7c99791ad5d9f3ef48ad6d464-Abstract-Conference.html).
  They use terminal input-output labels and algorithm-specific equivalent-input
  trajectory consistency, not the exact generic penalties tested here.
  This paper is a genuine stronger related baseline, not reproduced in this cycle.
- [CLRS official benchmark](https://github.com/google-deepmind/clrs) provides
  intermediate hints as optional supervised trajectories. Our own matched
  task panels are not CLRS benchmark reproductions.
- [Böther et al., 2022, MIS benchmark and solver audit](https://arxiv.org/abs/2201.10494).
  Classical heuristics are important controls for comparing learned
  combinatorial solvers. Detailed sources in the combinatorial directory.

No claim of scientific priority from this limited search; the intervention
and related mechanisms have substantial prior art.

## 1. Controlled architecture comparison

[Primary study](experiments/noise_architecture_transfer/RESULTS.md) ·
[Long stress tests](experiments/noise_architecture_transfer/long/RESULTS.md).
240 training endpoints and 240 frozen stress records, exact paired task,
checkpoint and compute checks, finite-difference verification of gated
BPTT. Six paired seeds, four learning objectives, two task domains.
Architectures approximately parameter-matched; actual arithmetic differs
(e.g. LSTM gates); comparisons within each architecture are controlled.
Hard-sign discrete uses STE from initialization (no semantic state labels).
Stateless two-layer shared processor removes own-state recurrence entirely,
while retaining child observation and shared graph update.

### NAND entire-graph pass

All internal gates correct on both 8-bit multiplier and 10k-gate
depth100 DAG (six independent training seeds):

| Architecture | Ordinary RL | Noise RL | Ordinary CE | Noise CE |
|---|---:|---:|---:|---:|
| Tanh | 0/6 | 5/6 | 0/6 | 5/6 |
| Hard sign | 2/6 | 2/6 | 1/6 | 3/6 |
| GRU | 0/6 | 6/6 | 1/6 | 6/6 |
| LSTM | 0/6 | 2/6 | 0/6 | 1/6 |
| Stateless shared MLP | 5/6 | 5/6 | 6/6 | 6/6 |

**Simpler architecture is sufficient on NAND.** Ordinary stateless CE
has reliable exact execution; ordinary stateless RL almost as good.
The original NAND result is therefore not evidence that noise is
necessary to learn certifiable computation. Richer GRU/LSTM nevertheless
do not automatically remove the gap. GRU noise gives the strongest
recurrent result, six of six in both objectives.

### Mixed MIN/RPS, all-reachable depth67 DAG

See all-domain and per-seed results in long report. Whole reachable
computational graph correct (%, averaged over all seeds):

| Architecture | Ordinary RL | Noise RL | Ordinary CE | Noise CE |
|---|---:|---:|---:|---:|
| Tanh | 4.0 | 38.9 | 3.4 | 42.1 |
| Hard sign | 13.9 | 50.9 | 44.1 | 78.4 |
| GRU | 14.2 | 68.6 | 17.6 | 60.9 |
| LSTM | 9.1 | 31.0 | 7.6 | 21.5 |
| Stateless MLP | 21.9 | 38.2 | 78.8 | 94.1 |

Stateless ordinary CE already strong, but noise improves fully reachable
DAG execution even without any self-state recurrence. On structured
balanced root tests stateless RL 61.68→81.32, CE91.08→98.46; matched
operator-flip pairs both correct RL34.05→55.86, CE85.94→94.99.
This is evidence against an explanation exclusively as own-state temporal
drift; it does not rule out compositional margin/representation effects.
Gated architectures are common but these implementations are not exact
reproductions of modern published networks.

## 2. Explicit stability interventions from identical competent checkpoints

[Full regularizer comparison](experiments/noise_stability_controls/RESULTS.md).
304 suffix runs across 19 exactly reconstructed competent forks. Original
relative gradient scale calibration had zero clean terminal gradient on
10/19 checkpoints, so could silently disable auxiliary penalty. Preserve
all those runs; prespecified nonzero-floor follow-up before retrieval of
outcomes. Table reports strong nonzero-floor alternatives and prior
exact matched ordinary/noise controls.

| Intervention | Deep irregular accuracy | Local clamp accuracy |
|---|---:|---:|
| Frozen | 61.10 | 62.54 |
| Ordinary continuation | 54.72 | 55.21 |
| Noise | 78.00 | 75.26 |
| Temporal consistency | 66.35 | 69.74 |
| Local Jacobian penalty | 71.58 | 77.06 |
| Local perturbation consistency | 71.34 | 78.46 |
| Full trajectory consistency | 65.79 | 73.46 |

Explicit regularization **recovers much of the benefit**, even exceeds
noise on local clamp robustness. Noise wins the deep endpoint under
the tested objectives; alternatives received extra arithmetic (temporal
and Jacobian ~1.5×, consistency ~2× recurrent node-ticks plus
calibration), but terminal update/proposal budgets are matched. This
is not perfect equal-FLOP comparison or exhaustive hyperparameter search.
The ten zero-clean-gradient forks: ordinary58.82, noise90.23, Jacobian88.29,
local consistency88.32. Nonzero-gradient stratum: ordinary50.16,
noise64.41, Jacobian53.02, local consistency52.47. Thus explicit penalties
can solve much of the saturated-gradient stability issue, whereas noise
retains a larger benefit in already-gradient-bearing models.
No uniqueness claim.

## 3. Actual NP-hard combinatorial optimization

[One-shot MaxCut and MIS](experiments/noise_combinatorial_optimization/RESULTS.md)
· [Sequential feasible MIS](experiments/noise_combinatorial_optimization/sequential_mis/RESULTS.md).
48 endpoints, independent validity verifiers, exact small optimum banks,
heuristic baselines larger. The input is the problem adjacency graph,
not a supplied solution/evaluation DAG. Terminal objective only. Score
is cut fraction or vertex fraction in valid independent set, not
proof of optimality at large sizes.

| Held-out problem | Ordinary RL | Noise RL | Classical reference |
|---|---:|---:|---:|
| MaxCut cubic128 | 86.60 | 86.07 | 90.69 spectral + refinement |
| MaxCut cubic256 | 86.58 | 85.93 | 90.62 spectral + refinement |
| One-shot MIS cubic256 | 9.26 | 9.36 | 43.68 min-degree best/8 |
| Sequential MIS cubic128 | 43.71 | 43.76 | 42.87 min-degree mean |
| Sequential MIS cubic256 | 43.73 | 43.82 | 42.90 min-degree mean |
| Sequential MIS bipartite128 | 50.00 | 50.00 | 50.00 min-degree mean |
| Sequential MIS ER128 | 52.88 | 52.94 | 52.67 min-degree mean |

One-shot MIS noise improves legality via tiny, poor-quality subsets.
Giving both arms a feasibility-preserving action interface (choose a
remaining vertex, remove it and neighbors) fixes the main bottleneck
and allows near-reference results. Noise now adds negligible quality.
This decisively negative optimization test distinguishes supplied
computation from discovering solutions. Scaling to large problem size
is approximation only; no P=NP implication.

## 4. Standard PyTorch recurrent attention without arithmetic graph

[Attention results](experiments/noise_torch_transformer_addition/RESULTS.md).
32 initial endpoints, 8901 parameters, relative-position bias, local
or global attention, LayerNorm/MLP, tied recurrence; all 4 objectives.
Input only aligned operand bits and carry/endpoint markers, not
supplied adder gates. All supervised arms native ~100%, RL arms
failed native competence. Random32 whole-word accuracy: global
CE and noise CE both0%; local CE27.26→29.50 noise. Random128 local
CE0→18.74, but other width/stress results mixed and native RL
fails. Not a reproduction of position-coupled Transformer paper.

Follow-up 16 matched terminal-RL continuations from all eight
ordinary CE native-competent checkpoints (new Adam identically reset
as old CE optimizer not saved). Key results:

| Processor | Branch | Native5 | Random16 | Random32 | Random64 |
|---|---|---:|---:|---:|---:|
| Global | Frozen CE | 100.00 | 8.30 | 0.00 | 0.00 |
| Global | Ordinary RL | 1.95 | 0.00 | 0.00 | 0.00 |
| Global | Noise RL | 99.47 | 7.70 | 0.00 | 0.00 |
| Local | Frozen CE | 100.00 | 61.26 | 27.26 | 15.62 |
| Local | Ordinary RL | 6.64 | 0.00 | 0.00 | 0.00 |
| Local | Noise RL | 96.47 | 52.21 | 19.57 | 4.69 |

Noise largely preserves competence against ordinary catastrophic
continuation, but does not beat frozen CE on deep random addition.
This is **preservation**, not new capability. The fixed aggressive
RL learning rate and reset optimizer are part of the comparison;
lower learning rates or other controls could also mitigate damage.
No claim that this applies to all attention architectures.

