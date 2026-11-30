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
