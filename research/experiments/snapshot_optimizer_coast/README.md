# Frozen optimizer-coast acquisition screen

## Registered hypothesis before screen

Historical exact replay found the unique portable regenerative marker
appearing between two zero-gradient Adam steps. Could existing checkpoints
contain useful procedures that ordinary terminal performance does not
expose, with retained optimizer momentum alone sufficient to discover
them? Screen **all** 56 base trajectories (seven assignment modes ×
eight seeds42–49, no offset variants), all 21 archived captures100..600,
not just selected high performers. From each capture independently fork
the archived float32 weights and Adam first/second moments, preserve
original clock and step size .003, and execute exactly 0,1,5,10,20
zero-gradient Adam updates. No reward queries during updates; no RL,
noise, action sampling, changes to learning rate, or selection of
coast length via evaluation. Counterfactual increments use the original
NumPy corridor.update implementation. Evaluate fixed policy at every
prespecified length; report all, including losses.

Screen both native6 (64 independent depth2 lengths1–2 boards, seed78220)
and long18 (64 depth2 lengths4–6 boards, seed78221). Mark/independent
confirmation for all states (initial or any coast endpoint) with screen
long18 >=.90 OR gain vs same capture's zero-coast score >=.20 while
long18 >=.75. Independently evaluate those prespecified candidates on
512 new depth2 length4–6 boards (seed78222). Mark probe uses the exact
existing donor/recipient banks (88121,88122), cut norm >=3, clipped
dose5.8 cross-board pulse separation >=.5 after12 ticks, without policy
training. This measures a narrowly defined portable signal; not a
necessary signature of all useful algorithms. Also mark the known
same42@600 pre-coast calibration state (already qualifies).
Candidate verification is post-hoc diagnostic and does not choose
a training checkpoint or optimize on validation. Report first-level
capture-weighted descriptive proportions and seed-level outcomes,
not 1,176 independent training replicates. Captures and coast horizons
strongly correlated. Since outcomes are selected on screen scores,
confirmatory independent bank is mandatory; don't interpret maxima
as population gains.

Extraction from existing capture JSON verifies all archived parameter
hashes and full Adam/RNG state hashes before writing compact arrays
of only weights and moments (RNG unused after restoration). Keep original
source checksums, update indices and state/parameter hashes in metadata.
No new reward-bearing training in this experiment. The copied corridor
and marker probe files are exact versions from the prior panels.

## Submission
Job 2978534, def-zhijing/debug, 192 CPUs, 15-minute request. Source
d520eca, all 66 source and compact capture fixture hashes verified.
Remote /scratch/memoozd/rrl/snapshot-coast-20261130-d520eca.
Four local tests pass; no new reward-bearing training.

## Frozen result-verification plan

After observing strong gains and losses, independently rederive all
5,880 endpoint parameter hashes using the zero-gradient Adam equations
(without calling corridor.update). Verify all 105 candidate scores and
marker signatures on the registered independent confirmation bank.
For each threshold crossing (>=.90 long18) on the initial screen,
also evaluate its uncoasted baseline and crossing endpoints on the
confirmation bank and a third independent 512-board bank, seed78223.
Call an acquisition/loss robust only when the same crossing occurs on
all three banks. This is selected-case verification, not a new
prospective policy-choice benchmark or selection of an optimal horizon.

Because high initial states can lose full performance while retaining a
local portable mark, apply the identical mark diagnostic also to all
screen crossing baselines and crossing endpoints **regardless of full
task score**. This is a frozen mechanism diagnostic motivated by the
previous positional spillover result, not a new search for high-scoring
policies. See crossing_marks.py/json.

## Results

Trillium job 2978534 completed; 5,880 endpoint parameter hashes independently
rederived using an implementation of zero-gradient Adam separate from
corridor.update. All hashes match, all 105 candidate confirmation scores
and marks match (max probability roundoff 1.98e-8). For each crossing,
baseline and changed endpoint tested on a further independent bank, all
existing policies frozen.

Across all 1,176 captures:

| Zero-gradient steps | Long18 mean | Native6 mean | Screen >=90% | gain >=20pt | loss >=20pt |
|---:|---:|---:|---:|---:|---:|
| 0 | 43.55% | 99.31% | 23 | 0 | 0 |
| 1 | 43.63% | 99.21% | 22 | 13 | 10 |
| 5 | 41.95% | 97.98% | 15 | 26 | 55 |
| 10 | 40.10% | 96.18% | 11 | 21 | 92 |
| 20 | 38.67% | 93.87% | 8 | 20 | 121 |

Strict robust threshold crossing requires initial screen, confirmation
and third fresh bank all cross the 90% exact long18 threshold in the
same direction. Counts below are endpoint / distinct captured checkpoint.
Correlated endpoints and captures are not independent training runs.

| Assignment mode | Newly high | Lost high | Initializations with newly high |
|---|---:|---:|---|
| Fixed | 0 / 0 | 0 / 0 | none |
| Independent | 4 / 4 | 10 / 4 | 42 |
| Permute no reuse | 9 / 6 | 12 / 3 | 42,47 |
| Same reuse | 4 / 4 | 10 / 4 | 42,47 |
| Root-only | 4 / 4 | 21 / 6 | 42,47 |
| Late-only | 7 / 7 | 6 / 2 | 42,47 |
| All-shared | 4 / 2 | 11 / 3 | 42 |
| Total | 32 / 27 | 70 / 22 | only 42,47 |

Three selected examples, third fresh 512-board bank:

- Independent-42@525 +20 steps: 24.09%→99.96% (126→512 sampled wins),
  parameter movement L2 .03277, native6 .99876→.99880.
- Root-only-47@500 +10: 25.01%→99.30% (131→506 wins),
  movement .03408, native6 .99711→.99893.
- All-shared-42@525 +5: 24.41%→98.54% (126→503 wins),
  movement .03059, native6 .99872→.99918.
- Original same-42@600 +20 loses 99.87%→70.32% (512→367),
  movement .02111, native6 remains .99885.

These establish strong score transitions with tiny parameter changes and
no new gradients, actions or rewards. The optimizer momentum proposed
a displacement learned from previous experiences; this is not learning
new knowledge without data. No prospective selector demonstrated, and
average coasting performance degrades. The effects occur only in the
initializations already prone to extrapolation, including ordinary
independent-noise and permuted no-reuse controls. Thus not a unique
snapshot-reuse result.

Of 105 candidate high/gain endpoints, four pass the established portable
marker signature: same-42@600 at coast lengths 0,1,5,10. Expanded crossing
diagnostic (all 154 crossing baselines/endpoints, irrespective of score)
finds two mark signatures: that same original state at 0 and 20. At 20
the marker remains active (cut norm 5.764, pulse separation .931, root
correct .998) despite lost full task score, consistent with prior
cross-boundary spillover finding. No new regenerative marker identified.
The signature is not an exhaustive characterization of all useful
computations, and no assertion about low-score noncrossing states.

Reproducible compact outputs: replay.py/json and crossing_marks.py/json.
No further reward-bearing training or checkpoint tuning.
