# Assignment reproduction: findings

All 71 registered runs completed, and pipeline audit passed. Historical
comparison against the previous 12 fixed/independent/same runs (seeds 42–45)
matches **exactly** in final weights, every historical eval panel, full fork
and switch hashes, and the training board hash. Thus the exceptional seed42
is an exact numerical reproduction, not merely a similar score. The newly
registered fresh banks and checkpoint captures reveal its non-uniqueness.

Final means (%), 8 paired initializations per arm, unperturbed evaluation.
Native tasks have the ordinary six-tick inference budget; longer tasks use
the same enlarged inference budget across every arm.

| Arm | Native longer6 | Native deeper6 | Fresh long18 | Fresh length7–9/32 | Fresh depth3/18 | Fresh depth4/12 | New seeds only long18 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed | 81.76 | 91.30 | 40.23 | 28.07 | 27.11 | 34.65 | 44.77 |
| Independent noise | 86.68 | 91.04 | 47.22 | 32.32 | 32.47 | 40.72 | 55.21 |
| Permuted unique donors | 86.21 | 90.00 | 54.39 | 34.79 | 37.66 | 51.53 | 55.66 |
| Same-observation reuse | 84.75 | 89.34 | 55.99 | 39.58 | 40.12 | 50.07 | 53.36 |
| Root-only reuse | 88.35 | 93.06 | 51.27 | 34.33 | 36.66 | 55.77 | 50.16 |
| Late-only reuse | 87.46 | 91.77 | 52.84 | 35.50 | 36.19 | 54.57 | 53.29 |
| Maximal sharing | 84.11 | 88.36 | 52.61 | 33.75 | 35.21 | 52.01 | 55.50 |

Realized reuse fraction by decision (root, second): fixed/independent/permute
(0,0), same (31.66%,31.09%), root-only (31.66%,0), late-only
(0,31.08%), maximal sharing (75.00%,74.07%). Root-only is modestly strongest
at native compute, exceeding independent on 6/8 paired seeds for each
longer/deeper endpoint, but this is one small mechanism panel; no general
superiority claim. There is no monotonic joint-sharing benefit, and final
same-reuse mean slightly trails the two no-reuse noisy controls on the
four new seeds alone. Same's overall fresh long18 advantage therefore cannot
be treated as confirmed independently of the historical outlier.

## Emergence and retention

The central new result is that nearly perfect long-reasoning procedures
were neither exclusive to snapshot reuse nor reliably retained once acquired.
Every noisy arm had 2/8 initializations with at least one sampled checkpoint
at 90% exact long18 success, always seeds 42 and 47. Fixed arm had 0/8
and achieved a maximum 59.5% across all captures. Checkpoints use a fixed
64-board subset of the earlier historical eval bank, while final fresh
evaluation uses independent 512-board banks; at 600 compare the capture
and historical full eval too.

| Noisy arm | Seed42 peak (ticks18) | Fresh final | Seed47 peak | Fresh final |
|---|---:|---:|---:|---:|
| Independent | 99.49 | 24.35 | 97.34 | 95.27 |
| Permutation/no reuse | 91.12 | 86.56 | 96.71 | 92.68 |
| Same reuse | 99.87 | 99.86 | 97.05 | 80.39 |
| Root-only | 99.96 | 66.30 | 96.13 | 69.19 |
| Late-only | 96.89 | 59.35 | 96.45 | 77.06 |
| Maximal share | 97.15 | 74.20 | 94.23 | 91.70 |

Independent seed42 reaches 98.5% at update400, then 99.5% at550 and
collapses by600 to24.4%. Root-only seed42 visits >=90% five times
(350,375,450,475,575), then falls to66.3%; maximal-share visits
>=90% at300,375,400. Same seed42 first hits threshold only at the final
sampled checkpoint. This does not prove continuously stable competence
between captures. But the independent arm's earlier parameters are worthy
of frozen fresh evaluation as a matched acquired procedure; no new
training needed to confirm whether these are genuine extrapolators.

## Assignment-only counterfactuals

All fifteen offset runs keep same initialization, training board stream,
perturbation seed and action RNG, and passed exact common-prefix learning
hash comparison. Only donor index selection RNG differs. All 15 reached
>=90% on the small historical long18 bank at some observed checkpoint.
Fresh final long18 exact mean success:

| Mode | offset0 | offset1 | offset2 | offset3 |
|---|---:|---:|---:|---:|
| Permutation, no reuse | 86.6 | 49.8 | 98.9 | 59.5 |
| Same | 99.9 | 79.5 | 80.0 | 85.6 |
| Root-only | 66.3 | 48.3 | 97.1 | 99.9 |
| Late-only | 59.3 | 42.9 | 49.8 | 51.3 |
| Maximal share | 74.2 | 99.5 | 63.3 | 98.3 |

These offset variants share initialization and are **not** independent
seeds. Their broad variation exposes strong optimization sensitivity to
the assignment schedule; in particular the *no-reuse* permutation control
can recreate near-perfect final performance. Combined with transient
independent-noise seed42 and fresh final success seed47, the evidence
now favors noise-enabled algorithm discovery plus stochastic retention,
rather than a reliable same-snapshot-specific benefit. Root-only merits
mechanistic examination of native reward tradeoffs but not indiscriminate
seed replication. Exact data and trajectory hashes (without large
parameter/momentum arrays) are preserved in compact_summary.json and
reproduced by summarize.py. No additional training occurred.

## Frozen gradient diagnostic

All seven fixed parameter panels completed 128 paired Monte Carlo draws
per arm, conditional on each fixed board bank. Relative to independent-noise
trace covariance:

| Frozen parameters | Permute | Same | Root-only | Late-only | All-shared | Fixed/no noise |
|---|---:|---:|---:|---:|---:|---:|
| Common100 | .92 | 1.05 | .86 | .93 | 1.58 | .11 |
| Fixed300 | 1.13 | 1.42 | 1.28 | 1.20 | 1.94 | .20 |
| Fixed600 | 1.34 | 1.25 | 1.37 | 1.03 | 1.94 | .13 |
| Independent300 | 1.10 | 1.08 | 1.08 | 1.00 | 1.10 | 1.03 |
| Independent600 | 1.42 | 1.21 | 1.03 | 1.17 | 1.26 | .04 |
| Same300 | 1.39 | 1.14 | 1.14 | 1.01 | 1.16 | .34 |
| Same600 | 1.14 | 1.02 | 1.00 | 1.00 | .83 | .21 |

No semantically valid noisy arm's paired mean difference norm exceeds 1.60
times the trace-based standard error of the mean difference vector. This is
descriptive (not a calibrated multivariate hypothesis test), consistent
with the conditional unbiasedness argument. Full same reuse does not
provide systematic variance reduction; maximal sharing increases covariance
substantially on the still-noise-naive fixed models. Fixed/no noise has a
different objective and often much lower gradient covariance because the
native task is near ceiling. At fixed600, fixed/noise-free generated zero
gradients in 120/128 batches while all noisy arms generated nonzero gradients
in all 128; at same600 independent produced 90 zero-gradient batches and
same 88. Noise thus restores reward variation at otherwise saturated
checkpoints; later the noisy objective saturates too. Marginal objective
change due noise is a stronger distinction than snapshot-induced joint
correlation; sampled gradients nevertheless modify optimization trajectories
(and Adam's state) differently. Exact numeric evidence in
[gradient_audit_result.json](gradient_audit_result.json). No additional
training or updates performed for these diagnostics.
