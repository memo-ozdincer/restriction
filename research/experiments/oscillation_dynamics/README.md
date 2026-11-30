# Frozen recurrent dynamics diagnostic (registered 2026-11-30)

Hypothesis: the phase-dependent decisions in seed45 replan_interrupt arise
from persistent deterministic latent-state oscillations (possibly distinct
attractors) rather than only a transient or weak probability oscillation.
Use the 24 existing frozen replan policies, no training, and independently
seeded long corridor boards (99011, 99012; 64 each). For each, evaluate
root-only latent dynamics for 192 ticks. Report output probability,
sign flips, input-dependent margin, lag residuals in late windows,
minimal approximate recurrence period at fixed thresholds, and paired
perturbation recovery. Compare all six interventions across seeds before
making claims about specificity. Distinguish stable fixed points, approximate
cycles, and unresolved dynamics. Check same-goal continuation equality
against native forward implementation. For selected seed45, test whether
small random perturbations or opposite-goal prethought converge to the
same phase trajectories modulo sample-specific lag. No intervention
success claim, no parameter fitting, no training. The fresh-bank policy
selection is post hoc based on already observed seed45 phenomenon.

## Outcome-motivated second diagnostic

The initial run found persistent, high-amplitude action switching in most
replan policies, and a near-exact period-two attractor in one policy.
To decide whether unresolved trajectories represent merely very long cycles
or sensitive dynamics, estimate finite-time maximal Lyapunov exponents
using analytic tangent-vector propagation (renormalizing each tick), 128
burn-in ticks followed by 256 tangent steps, on both fresh banks. No
new training. Positive estimates are evidence for local expansion along
sampled trajectories, not proof of deterministic chaos (finite horizon,
finite precision). Compare frozen ordinary and replan policies. Check
analytic JVP against symmetric finite difference on representative inputs.

A zero-crossing alone can be numerically inconsequential (e.g. period-two
readouts hovering near chance), so the follow-up records the fraction of
boards with posterior probability crossing BOTH <.25 and >.75 in the late
window. This threshold is descriptive and chosen after observing the
initial weak-vs-strong amplitude distinction; it does not determine training
or selected policies.

## Results

All 24 archived policies ×2 fresh banks ×64 boards evaluated, 3,072
policy-board observations, with shared board seeds across policies.

| Mode | Any sign flip (out of 512) | Strong flips (<25% and >75%) | Approx. period 1 | No period <=48 | Median finite-time tangent exponent | Positive exponent cases |
|---|---:|---:|---:|---:|---:|---:|
| Reset | 0 | 0 | 512 | 0 | -0.6664 | 0 |
| Noise6 | 1 | 0 | 512 | 0 | -0.5353 | 0 |
| Ordinary12 | 0 | 0 | 505 | 7 | -0.3850 | 1 |
| Replan | 509 | 381 | 0 | 389 | +0.0007 | 268 |
| Replan+noise | 375 | 225 | 67 | 411 | -0.0005 | 242 |
| Replan+interruption | 512 | 488 | 0 | 512 | +0.0048 | 420 |

Approximate period = smallest lag with mean valid-coordinate RMS
difference <1e-3 over the last 32 ticks, or unresolved if no lag<=48.
Strong flips and simple sign flips refer to the last 64 ticks of 192.
These counts pool repeated boards and four policies per mode; not
independent population replicates. All modes except reset/noise6
share two-segment recurrence; their schedule differences documented
in original panel. The contrast is striking: **8/8 pure-replan and
interruption policies exhibit persistent latent-state oscillations**;
the noise-added replan arm has two strong oscillators and two mostly
weak/irregular ones. Ordinary controls almost all settle.

Replan seed43 has a near-exact period-two attractor on 119/128 boards,
yet median output probability range only ~.015: oscillatory hidden
states do not necessarily support meaningful decision oscillations.
The other pure replan and interruption examples mostly have no
detected short period but repeatedly swing between near opposite
decision preferences. Do not describe all as stable periodic clocks.

Seed45 replan_interrupt finite-time exponent +.0472 and +.0495 per
tick (median two independent banks), positive 60/64 and 61/64.
This is consistent with sensitive dynamics, not proof of chaos.
Same-goal continuation exactly matches method's native recurrence.
Perturbation at tick96: opposite-target initialization remains
different despite true target restored for 96 ticks: median RMS
0.659/0.711; even best phase alignment over offsets -32..16 leaves
0.508/0.510. Tiny Gaussian perturbations (std 1e-4) yield median
late RMS .00369/.00203 but maxima .373/.214, while std .01 yields
median .271/.212. Thus some states amplify tiny changes, and opposite
goal histories do not reduce simply to same trajectory shifted in time.
No need to claim distinct infinite-horizon attractors from this data.

Reproduction from repo root (NumPy/matplotlib only for plotting):

```sh
OPENBLAS_NUM_THREADS=1 python3 research/experiments/oscillation_dynamics/probe.py
OPENBLAS_NUM_THREADS=1 python3 research/experiments/oscillation_dynamics/tangent.py
python3 research/experiments/oscillation_dynamics/plot.py
```

No training or cluster submissions. Policy source hashes in results.json,
native forward equality assertion on each bank, analytic JVP against
finite differences; exact deterministic sampling of geometries.

## Replication panel frozen extension (registered before running)

The 29 newly trained replication records distinguish stale-goal continuation,
same-goal interruption, and jittered boundaries. Apply exactly the same
state-recurrence and tangent-growth probes to these records only, on two
unused 64-board banks (99013, 99014); include offset-zero replay as a
numerical cross-check but exclude it from seven-arm means. Hypothesis:
strong readout oscillation reflects sustained nonconvergent dynamics and
local tangent expansion; same-goal interruption and randomized phase
boundaries may separate these properties from stale-goal training.
Compute per-policy-board binary strong-flip / positive tangent-growth
cross-tab and point-biserial correlation; report same-state recurrence,
not just output flips. Because weak cycles may be stable, positive
expansion is not required for oscillation. Tangent calculation begins
later than the readout window and is not a causal diagnosis. No training.

### Replication extension results

| Mode | Strong flips /512 | Approx. period 1 | No recurrence <=48 | Median tangent exponent | Positive tangent cases |
|---|---:|---:|---:|---:|---:|
| Reset | 0 | 512 | 0 | -.5624 | 0 |
| Ordinary 12 | 0 | 512 | 0 | -.5237 | 0 |
| Same-goal interruption | 0 | 499 | 7 | -.4779 | 0 |
| Replan | 444 | 0 | 512 | +.000184 | 262 |
| Replan + interruption | 261 | 0 | 512 | +.001206 | 300 |
| Jitter replan | 354 | 0 | 512 | +.000895 | 310 |
| Jitter interruption | 298 | 0 | 512 | -.000548 | 206 |

Strong = P(correct first branch) at some late tick <.25 and at
another >.75; late window ticks129–192. Same-goal interruption had
six additional cases with approximate periods >1 and seven unresolved.
All 16 stale-retained policies showed persistent sign switching on
essentially all boards (2047/2048), unresolved recurrence in every
case. All 12 controls had zero strong flips; 1523/1536 approximate
fixed point. The historical offset-zero reproduction also oscillates
strongly on all 128 fresh boards, median tangent exponent .0477/.0406.

**Stale history appears essential in this controlled family; interruption
alone is insufficient, and random boundary does not remove the effect.**
This is a frozen diagnostic on the same new policies, not new training.

The relationship between strong output oscillation and tangent growth
is nuanced: among all 3584 paired cases (excluding replay), 678 have
both strong flips and positive FTLE, 679 strong flips but nonpositive
FTLE, 400 nonstrong but positive, 1827 neither. Pooled point-biserial
correlation +.585, but this is heavily confounded by intervention
groups. Within replan +.045, replan+interruption +.371, jitter replan
-.706, jitter+interruption -.034. In particular, jitter-replan seed45
has high positive exponent and almost no high-amplitude readout flips;
conversely several robust sign-switching policies have low/negative
finite-time exponent. Do not equate an oscillating decision with
chaos, nor a near-zero finite-time exponent with a mathematically
established limit cycle. The two diagnostics use different time windows.

Run:
```sh
OPENBLAS_NUM_THREADS=1 python3 research/experiments/oscillation_dynamics/replication_probe.py
```
Outputs replication_results.json (full records including source file
SHA256, bank seeds, validation, and per-board tangent growth),
replication_summary.json (paired-case aggregates).
