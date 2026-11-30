# Successful-behavior-protected parameter noise in terminal-reward AC

This pilot examines whether exploration in policy weight space can avoid overwriting useful behaviors. The native AC action alphabet, task bank, exact goal predicate, and binary terminal reward are unchanged. The same saved final ordinary policy initializes all four arms per seed; fresh Adam state in all arms, so this is not a bit-for-bit continuation of the previous run. No held-out gateway state, distance, action, or trajectory is used to choose perturbations or updates.

## Mechanism

At a competent policy, draw 64 distinct states uniformly from its independently replayed successful **training-root** rollouts. For each legal action at these states construct a row of a weighted log-policy gradient Jacobian, `sqrt(P(a|s))∇logP(a|s)`. The weighted score Gram corresponds to empirical categorical Fisher. Let `U` be an orthonormal basis for its numerically nonzero row span. Project Gaussian noise `z` to `(I-UUᵀ)z` and normalize to a chosen Euclidean magnitude. This is first-order local preservation on sampled states, not an exact invariance or globally protected skill. Independent successful states excluded from the Jacobian assess off-anchor retention. Uniform random graph states measure outside-state policy change. No solver labels are used for construction. The protected ranks are 411, 438, 331, 318 out of 3,628 parameters. `test_experiment.py` verifies null-space direction and finite-difference score gradient at perturbed weights.

## Frozen geometry

Four independent directions per seed, four amplitudes, each of four seeds. Compare equal-norm isotropic directions, projected null directions, and row-space directions as a positive disruption control. Root rollouts use matched RNG, 64 per root. Exact finite-horizon DP for direction zero at the largest preregistered 25%-norm scale (not selection on heldout), all seeds:

| Weight mode | Train barrier | Train control | Train moderate | Test barrier | Test control | Test moderate |
|---|---:|---:|---:|---:|---:|---:|
| Ordinary baseline | 47.06% | 55.45% | 87.40% | 3.20% | 30.03% | 19.20% |
| Isotropic | 45.16% | 52.80% | 85.84% | 6.66% | 24.23% | 18.24% |
| Projected null | 46.92% | 55.33% | 86.88% | 5.47% | 29.34% | 18.97% |
| Row space | 8.29% | 9.55% | 34.27% | 0.67% | 1.29% | 7.29% |

Across 16 independently drawn 25%-norm directions (sampled root checks), average barrier success 4.74% null, 5.91% iso, 1.03% row, 2.64% unperturbed. Importantly, random perturbations sometimes expose useful solutions even without labels, but the protected directions trade some of isotropic's exploratory gain for better retention. No claim of statistical significance from selected roots.

| Mean KL at 25%-norm | Projected null | Isotropic | Row space |
|---|---:|---:|---:|
| Protected states | .000891 | .06888 | .76102 |
| Independent successful states | .01179 | .04985 | .59347 |
| Random graph states | .03853 | .09070 | .52794 |

The geometric mechanism functions but its retention is local. Training-selected scale .25 follows the preregistered rule (protected states mean KL <=.03 and random graph states mean KL >=.01, largest available norm). The smaller fractions did not satisfy the latter floor. Independent protected-state KL is *not* zero: null directions are not a general preservation guarantee.

## Training loop

300 updates, first 200 half of 8 groups receive coherent per-group parameter noise; final 100 ordinary training. 32 rollouts per group, H64. Central parameter gradient is evaluated at actual per-group generating weights (fixed perturbation within a rollout), accumulated to central mean with Adam. Projection is refreshed each 100 updates using independently replayed successful training-root trajectories. Amplitude fixed to 25% of initial weight norm, projection held constant for block. Other arms: ordinary, equal-norm isotropic and isotropic reduced by bisection to approximately match projected protected-state KL. Same train task schedule, reward, rollout groups, central architecture, optimizer and initialized weights. Ordinary loop shares group-by-group RNG/gradient code, not bitwise reproduction of prior AC trainer; protection computations charged all arms. Final evaluation no noise; no candidate selection based on heldout. Actual calls vary due to early termination, projection/Jacobian work is extra weight computation beyond equal native verifier/interaction padded slots.

Exact H64 mean over 4 paired seeds, 4 test barrier roots, 4 test control roots, 10 test moderate roots:

| Arm | Train barrier | Train control | Train moderate | Test barrier | Test control | Test moderate |
|---|---:|---:|---:|---:|---:|---:|
| Ordinary | 49.47% | 55.41% | 88.58% | **6.26%** | 29.56% | 20.07% |
| Equal norm isotropic | 49.89% | 55.50% | 87.43% | 6.15% | 30.06% | 18.51% |
| Projected null | 47.08% | 55.41% | 84.66% | 1.15% | 30.68% | 20.21% |
| Protected-KL matched iso | 55.28% | 58.09% | 87.04% | 0.36% | 35.43% | 19.95% |

Mean heldout barrier probability per seed 42,43,44,45 (%):

| Arm | 42 | 43 | 44 | 45 |
|---|---:|---:|---:|---:|
| Ordinary | .560 | .072 | 23.970 | .422 |
| Equal norm isotropic | .029 | .727 | 23.584 | .261 |
| Projected null | .111 | .040 | 3.323 | 1.121 |
| Protected KL matched iso | .105 | .252 | .894 | .185 |

Aggregate ordinary and equal-norm isotropic results are dominated by seed44, not general barrier competence. Projected null loses that favorable behavior; one seed shows small improvement. At sampled update 100/200/300, mean test barrier ordinary 5.52/8.30/6.59%; iso 5.91/6.69/6.25%; null 1.27/3.13/1.17%; matched iso 1.51/4.93/.68%. No evidence of a temporary large gain erased only by final specialization.

Actual mean successful-state KL over noise groups is ~.00260 null vs .05177 isotropic, matched iso ~.00329 (different own-policy anchors; not exact paired KL equality). Iso-KL retained train-root performance better but did not solve barrier tasks more often. This particularly undermines the claim that simply preserving currently successful behavior while exploring other parameter-space directions yields generalizable new mathematics. It does not rule out selecting perturbations with terminal-verifier success or changing learning geometry. No more seeds or scale merely to polish this negative result.

## Prior art / distinction

- [Plappert et al., Parameter Space Noise for Exploration](https://arxiv.org/abs/1706.01905) already introduced trajectory-coherent parameter noise, including curvature/behavior-distance adaptation. Random weight noise and Fisher geometry alone are not novel.
- [PSN-RLVR](https://arxiv.org/abs/2602.02555) perturbs LLM policy weights before generation and uses importance corrections/surrogate noise scheduling. [3PO](https://arxiv.org/abs/2608.09805) learns a posterior over policy parameters, varying rollout grouping. Thus parameter-space exploration for mathematical RLVR is directly established.
- [Orthogonal Gradient Descent](https://arxiv.org/abs/1910.07104) explicitly projects learning updates to preserve previous output functions; EWC and Fisher-trust-region methods are adjacent. Our specific construction projects *exploration perturbations*, not gradient updates, to preserve states encountered in verified successful trajectories of the same task distribution. No claim of novelty from this combination or coverage of all literature.

## Provenance

Trillium 2978433, def-zhijing compute, 192 CPU allocation, 33 s completed exit 0. `source.sha256`, `remote_source.sha256`, `results.sha256`, `remote_results.sha256`, `scheduler_evidence.txt`, `scheduler_log.txt` preserve source/output evidence. Parent baseline source and checkpoint paths pinned by source commit and baseline checksums; no checkpoint optimizer data available. Sixteen training JSON + NPZ pairs; four frozen JSON and scale.json. Local frozen smoke seed45 archived, same script as cluster frozen stage prior to training-only iso-KL control addition. All rewarded paths replayed by unchanged independent AC reducer in original baseline `rollout`, training and evaluation. Two local unit tests passed. Exact DP uses normalized float64 probabilities, not exact symbolic arithmetic. Scope: one small MLP, finite cap11 state graph, held-out orientations in same barrier family, no conjecture claims. Source snapshot contains no new reward mechanism.
