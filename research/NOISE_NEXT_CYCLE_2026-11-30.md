# Learned execution: reliability, certification and compositional transfer

## Frozen timing before training

[Timing and residual gate audit](experiments/noise_nand_timing_certificate/TIMING_RESULTS.md)
([figure](experiments/noise_nand_timing_certificate/timing.png)).
32 saved policies, 5 matched circuit banks, 160 panels, every tick through
8(D+1), including paired random/long-carry operands and every internal
gate. The primary pass requires all outputs and internal NAND gates
correct. The extension does not replace the original registered score.

| Parameters | Objective | Ordinary registered → extended | Noise registered → extended |
|---:|---|---:|---:|
| 22 | RL | 0/3 → 1/3 | 3/3 → 3/3 |
| 22 | CE | 0/3 → 1/3 | 3/3 → 3/3 |
| 58 | RL | 0/3 → 0/3 | 2/3 → 2/3 |
| 58 | CE | 0/3 → 0/3 | 2/3 → 2/3 |
| 593 | RL | 0/4 → 0/4 | 3/4 → 4/4 |

On the 1024-bit prefix adder (depth44), 22p ordinary RL 2/24→8/24,
noise24/24→24/24. Median persistently correct tick among successful
cases 97 ordinary vs43 noise. Larger original noise RL 27/32→32/32,
ordinary remains 0/32 at 360 ticks. Some gains are inference efficiency,
but many failures persist. First persistent means within the finite
window. Every residual wrong gate/output node ID is archived and
reconciled to the registered counts. Earlier 4111 wrong-bit count was
pooled across 8 operands x 1025 output bits=8200, not one 1024-bit word.

## Certificate for the actual learned weights

[Formal certificate](experiments/noise_nand_timing_certificate/CERTIFICATE.md)
and [rational checker](experiments/noise_nand_timing_certificate/certificate.py).

For archived categorical width2 noisy RL seed42, with exact saved binary32
coefficients treated as real numbers, recurrent hidden update
h(t+1)=tanh(h(t)S+(h_a(t)+h_b(t))L+o)+e(t), where each coordinate error
|e|≤1e-5, has verified invariant rectangles for leaf values and all
predecessor types. The checker validates both leaf encodings, all 25
ordered predecessor-region combinations, attraction from the global box,
persistence and greedy output margin. Induction implies each node of
depth d enters a correct invariant region by 15+5d ticks and remains
correct. Thus a finite DAG of depth D has guaranteed eventual exact
greedy outputs under the stated dynamics and bounded errors. No
assumption that the model has theta-like logic coefficients or that a
hand-designed replacement represents the learned weights.

Binary32 implementation corollary conditional on conservative
round-to-nearest affine arithmetic (bound ~2.30e-6) and tanh absolute
error ≤7.70e-6; minimum certified machine logit margin ~0.1782.
The platform libm approximation is not itself globally certified.
Bound is conservative and can exceed experimental registered ticks.
Certificate is for *one* trained checkpoint, not every successful seed,
and supplied acyclic Boolean graphs, not general programs or algorithm
synthesis.

## Competent checkpoint fork and prospective prediction

[Complete results](experiments/noise_competent_fork/RESULTS.md).
36 new distinct C3/C4 operations, two seeds. Before any outcomes:
ridge predictor fitted to previous C3/C4 table properties; fixed
high/low threshold, independent native competence and headroom criteria.
Train 72 ordinary prefixes, require all primitive entries at six ticks
and ≥95% native expected. 19/72 qualified (12/36 distinct tables);
16/36 C3 seeds, 3/36 C4 seeds. No checkpoint shopping or replaced
failures. Frozen, ordinary and noisy continuations from identical
weights/Adam/RNG, 1200 matched updates each.

| Endpoint | Frozen | Ordinary | Noise |
|---|---:|---:|---:|
| Native expected | 99.72 | 99.19 | 99.88 |
| Primitive retained (policies) | 19/19 | 19/19 | 18/19 |
| Irregular256 expected | 61.10 | 54.72 | 78.00 |
| Irregular256 extended expected | 61.20 | 53.88 | 77.52 |
| Local clamped-child accuracy (policy mean) | 62.54 | 55.21 | 75.26 |
| Entire irregular graph exact | 5.43 | 5.26 | 34.50 |

+23.28 pp seed-weighted vs ordinary (17/19 pairs positive); +20.66 pp
equal-table weight. 18/19 pairs both retain all primitive entries,
paired gain +24.58 pp therein (post-treatment diagnostic rather than
primary). More time does not close the gap. Model need not discover
new primitive rule, since it was already verified at the fork.

Prospective prediction among 12 qualified distinct tables: high
predicted gain (8) +29.50 pp, low (4) +3.00 pp, Spearman 0.4965.
The 36-table full panel qualification rate is explicit and the
predictor is not yet validated across unqualified tables/new cardinalities.
Predeclared headroom: frozen accuracy≤85% (15 pairs), ordinary loses
7.77pp vs frozen, noise gains21.52pp; ordinary→noise +29.28pp. Above85%
(4 pairs), +0.79pp. Useful provisional indicator, not an established
universal property law.

## Mixed MIN and cyclic tournament

[Complete mixed-operator study](experiments/noise_mixed_operator_transfer/RESULTS.md).
32 homogeneous-only endpoints, 64 matched continuation endpoints,
96 further fully reachable structured-DAG evaluation records.
One shared network, operator marker at each node; train trees
homogeneous only, test novel mixed trees. All endpoints accounted for.
The predeclared failure trigger fired; fork each endpoint with intact
optimizer and random streams into homogeneous-only vs 50% shallow mixed
training, 1200 identical-budget updates.

| Endpoint | RL | Noise RL | CE | Noise CE |
|---|---:|---:|---:|---:|
| Homogeneous-only tiny mixed | 87.42 | 90.38 | 91.02 | 95.94 |
| Shallow mixed exposure, tiny mixed | 96.76 | 98.66 | 100 | 100 |
| Shallow mixed exposure, balanced depth8 mixed | 55.54 | 74.68 | 71.68 | 92.04 |
| Shallow mixed exposure, structured DAG | 58.46 | 67.84 | 59.15 | 87.06 |
| Structured DAG operator-flip pairs both correct | 12.45 | 32.62 | 14.45 | 78.12 |

The matched homogeneous continuations reached 39.77%/43.77%/45.21%/
50.93% depth8 balanced respectively; thus mixed exposure is helpful
in all arms and noise amplifies the deep gain. Joint phase1 qualified
RL pairs (only five) on balanced depth8 44.92→47.66%; mere mastery
of separate operations does *not* guarantee composition. Even after
shallow experience noisy RL is imperfect. This is a useful capability
boundary, not a universal compositionality claim.

## Direct-on-circuit noise arm

[Direct noisy control](experiments/noise_direct_circuit_control/RESULTS.md).
Eight exact paired runs. Original initialization, full-output terminal
RL, Gaussian .3 every hidden update, identical task/action streams,
optimizer, examples and counted node-tick budget. No noise at eval.

| Task | Direct ordinary 1× | Direct noise 1× | Direct ordinary 5× | Direct noise 5× | Frozen tiny noise |
|---|---:|---:|---:|---:|---:|
| Multiply | 1.440 | 1.818 | 9.067 | 9.068 | 99.958 |
| Popcount | 3.764 | 3.791 | 3.811 | 3.808 | 99.586 |

Direct noise hardly matters. Smaller-task learning + noise produces
the transfer; merely injecting noise in direct expensive terminal
training does not. Scope is learning execution on supplied graphs, not
inventing arithmetic algorithms.


## Fresh independently trained executor reliability

[Full seed panel and timings](experiments/noise_reliable_executor/RESULTS.md).
160 new endpoints: 20 prespecified seeds (100–119) × two widths ×
four objectives. Final update3000, no checkpoint selection. Every model
tested on the identical exhaustive 65536-pair multiplier (1306 gates,
depth70), two 64-bit adder implementations on the same 64 operands
(32 random plus 32 forced carry chains), and two 100000-gate DAGs
(depth10/100, every gate scored, four inputs each). Primary is exact
greedy at 2(D+1) on every case; no native qualification or early abort.
Timing from all add/DAG cases and a prespecified 32-pair multiplier
subset through 4(D+1). 10,485,760 exhaustive multiplication policy/input
pairs evaluated. Exact independent Boolean oracle verified all 65536
arithmetic references, paired adder inputs, labels and gate counts.

| Params | Objective | Native ≥99% | Exhaustive multiplication | Entire battery | Wilson 95% interval |
|---:|---|---:|---:|---:|---:|
| 22 | RL | 14/20 | 3/20 | 2/20 | 2.8–30.1% |
| 22 | Noise RL | 14/20 | 14/20 | 14/20 | 48.1–85.5% |
| 22 | CE | 13/20 | 3/20 | 2/20 | 2.8–30.1% |
| 22 | Noise CE | 12/20 | 12/20 | 12/20 | 38.7–78.1% |
| 58 | RL | 14/20 | 0/20 | 0/20 | 0.0–16.1% |
| 58 | Noise RL | 15/20 | 15/20 | 15/20 | 53.1–88.8% |
| 58 | CE | 15/20 | 0/20 | 0/20 | 0.0–16.1% |
| 58 | Noise CE | 15/20 | 15/20 | 15/20 | 53.1–88.8% |

Every native-competent noisy model in all four width/objective groups
passes the entire battery (56/56 across groups), while failing-native
noisy models all fail the battery. Ordinary model counts: 2/14
22-RL, 2/13 22-CE, 0/14 58-RL, 0/15 58-CE among native competent.
This is a post-training diagnostic, not the primary unconditional
seed measure. Width4 dip in original three-seed panel does not
replicate as a negative width effect. Across paired seeds noise never
turns an ordinary full-battery success into a failure: 12 RL gains at
22p, 15 at 58p; 10 CE gains at 22p, 15 at 58p. The 56 noisy passing
models give 44.8M correct scored gate outputs over the two DAG banks.

Extended timing-subset full passes at 22p ordinary RL 6/20 vs noisy
14/20; 58p ordinary RL 5/20 vs noisy 15/20. CE 7/20 vs12/20
and 6/20 vs15/20. These extended numbers are **not full exhaustive
multiplication** at extended time. Among settled cases, 22p RL
median first persistent multiplier tick97 ordinary vs45 noise;
58p RL113 vs42. Report residual gate counts and denominators in raw
results and summary. Early lucky correct outputs followed by wrong
ones occur even in eventual correct noise models; do not mistake
first correctness for convergence.

## Completion and provenance

All jobs completed exit0, def-zhijing: 2981920 (frozen timing),
2981983 (residual gate identities), 2981933 (fresh seeds/exhaustive
battery 9m24s), 2981938 (competent forks), 2981925/2981954
(mixed operator study), 2981946 (direct noisy controls).
Source snapshots, remote hashes, exact checkpoint forks, per-model
records and accounting in each experiment folder. Fresh training
and evaluation manifests checked; independent subagent reviewed
source, entire exhaustive arithmetic oracle, labels, hashes and
timing definitions. No jobs remain pending from this cycle.
