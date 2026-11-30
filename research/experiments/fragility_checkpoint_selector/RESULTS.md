# Frozen checkpoint capture and selectivity: result summary

Completed locally using archived checkpoints; no new training or remote job.
The 71 trajectories supply 1,491 captures (21 each). Main cohort 56
trajectories, seven modes and eight seeds; offset cohort 15 trajectories
all sharing seed42 and not statistically independent. All long scores
below are exact per-board terminal success probabilities averaged across
boards, not observed one-attempt Bernoulli counts.

## Native-only checkpoint selection failed to reliably detect peaks

Twelve of 56 base trajectories had at least one capture with ≥90% fresh
long18 performance. The table gives selected long18 mean and number
of trajectories where the selected checkpoint reached 90%; denominator
for capture rates is six oracle-positive trajectories in each split.

| Rule | Development mean / count | Confirmation mean / count | Offset mean / count |
|---|---:|---:|---:|
| final | 49.3% / 1 | 53.1% / 3 | 74.1% / 5 |
| fixed random | 47.1% / 2 | 45.6% / 0 | 62.3% / 2 |
| native six-tick quality | 51.0% / 2 | 50.3% / 2 | 76.6% / 4 |
| robust across recurrent depths | 54.1% / 0 | 49.4% / 0 | 66.4% / 1 |
| robust including five virtual Adam coast steps | 52.4% / 0 | 48.3% / 0 | 61.0% / 0 |
| first threshold crossing | 49.3% / 0 | 46.8% / 0 | 63.7% / 0 |

Native selector costs 238,178,304 padded and 187,508,160 valid
recurrent node ticks in Phase A. The saved selection SHA256 was
949e059028bf6110f81ea9f992c0cf74814c88f58629de86242612f18c77e179;
fresh long validation read it only after it was fixed. Details in
`selection.json`, `results.json`, and `README.md`.

## Latent diagnostics did not rescue general checkpoint detection

Registered in `LATENT_PLAN.md` before calculating the latent scores.
All intrinsic scores use only native states, clean terminal verifier
and model-local intervention of goal signal or latent nuisance; no long
labels used. Ridge diagnostic DOES use development long labels, so is
not a proposed intrinsic selector. It is evaluated out-of-fit on new seeds
and the same seed42 offsets are explicitly not independent confirmation.

| Rule | Development mean / count | Confirmation mean / count | Offsets mean / count |
|---|---:|---:|---:|
| goal-off persistence | 53.2% / 1 | 47.1% / 0 | 81.4% / 6 |
| target/distractor selectivity | 53.2% / 0 | 50.9% / 0 | 58.3% / 0 |
| equal-norm nuisance robustness | 47.3% / 0 | 47.7% / 0 | 55.1% / 0 |
| development-supervised ridge | 58.0% / 3 | 46.8% / 1 | 79.4% / 7 |

Native latent inference costs 446,584,320 padded and 351,577,800 valid
node ticks. Frozen selection hash
9e762327872907a8683994e2d064d80701c4fd9e1204b7708083fa4cb0138bf2.
Separate confirmation seeds were not used for fitting, but the historical
aggregate timeline of these seeds was already known to the project.
The improvement on offsets is exploratory and may reflect particular
seed42 dynamics; no claim that these scores generalize.

## Portfolio of checkpoints did not provide a matched-inference benefit

Fixed uniformly spaced checkpoints, equal sample count against final
policy repeated sampling (not deterministic greedy); exact pass@k per
board, using the ordinary verifier. No held-out selection.

| Confirmation bank | k | Portfolio | Final repeat |
|---|---:|---:|---:|
| long18 | 3 | 81.39% | 84.89% |
| long18 | 5 | 92.99% | 94.64% |
| long18 | 21 | 99.9899% | 99.9905% |
| giant32 | 3 | 65.67% | 67.64% |
| giant32 | 5 | 81.83% | 82.94% |
| giant32 | 21 | 99.8526% | 99.8547% |

The JSON field `inference_node_ticks_per_test` denotes padded node-ticks
for the entire evaluation bank at that k, not for one board. Costs
are identical between arms; portfolio stores more weights.
At most negligible gains on development at saturation; no consistent
benefit. See `PORTFOLIO_PLAN.md`, `portfolio.json`.

## Direct-long learned algorithms have distinct failure locations

Frozen audit of 20 endpoints and their three ordinary/coast forks;
64 fresh boards per bank, same exact verifier, goal/no-goal hidden
interventions only for diagnostics. Long18 conditional correct
junction probabilities (conditioned on the true preceding route):

| Model | Fork | First | Second |
|---|---|---:|---:|
| Direct long-budget44 (qualified) | endpoint | 82.76% | 99.20% |
| | Adam coast100 | 50.09% | 99.67% |
| | retained ordinary100 | 50.00% | 54.97% |
| | reset ordinary100 | 50.00% | 49.99% |
| Short noise42 (qualified) | endpoint | 94.38% | 99.99% |
| | Adam coast100 | 50.00% | 50.07% |
| | retained ordinary100 | 80.15% | 99.99% |
| | reset ordinary100 | 50.00% | 51.71% |

Direct long-attempts45 (near-qualified only) also loses first more
than second under coasting. These are not seed-matched successful pairs
(two qualified endpoints total); descriptive rather than population
claim. The earlier snapshot mechanism specifically preserved the first
decision and destroyed the second through goal signal spillover. The
new audit shows optimizer drift's destructive behavior is not universal
in location, even within the same environment and architecture.
See `DIRECT_SELECTIVITY.md`, `direct_selectivity.json` and the
`../fragility_full_corridor/README.md` experimental specification.

## Decision

Do not tune the native selectors after seeing these results or launch
more runs solely to replicate. This set of tests rejects the specific
proposal that generic short-distribution persistence or local
robustness reveals long-horizon generalization. It does not show that
such detection is impossible. The higher-performing states can be
transient and observationally nearly identical at the native terminal
verifier. Finding a mechanistic invariant, or an optimizer intervention
that preserves such states without detecting them, remains open.
