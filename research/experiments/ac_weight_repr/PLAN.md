# Frozen weight-level analysis of AC gateway

Registered before evaluation (2026-11-30). No reward, training or environment
changes. Existing cap11 graph, exact transition SHA and prior saved weights.
Treat root340520/seed45 as the discovery case, not independent evidence.

Hypotheses: (1) changes between successful branch and ordinary same-seed
checkpoints may be causally localized to the hidden representation or output
readout; transplant trunk vs head while retaining other blocks. (2) A
continuous weight difference direction might improve gateway access without
destroying downstream execution, and transfer to other roots. (3) Other
seeds provide genuine failure controls; direction magnitude alone could
account for effects (norm-matched random and sign reversal). (4) At exactly
the same state and frozen policy, success/failure episodes have identical
hidden representation; only subsequent sampled actions differ. Contrast
root-conditioned success/failure first-action distributions using exact
finite-horizon recurrence, not post-hoc winner-trajectory activation
differences mistaken for causal representation differences.

Run all four saved seeds with common/ordinary/branch baselines; hybrid
ordinary trunk+branch head, branch trunk+ordinary head; whole branch-minus-
ordinary interpolation alpha -0.5, 0.25,0.5,0.75,1.5 (0,1 are baselines);
three independently seeded random per-block norm-matched alpha0.5 controls.
Primary outcome exact H64 success across existing heldout barrier/control/
moderate roots, secondary gateway entry and conditional success at seed45's
discovery root. Include training roots, record graph/component and all
weights and source hashes. No selection from test labels to optimize model.
Interventions shown conditional on known successful donor are oracle-assisted
diagnosis, not a new RL algorithm. Exact evaluation is sparse transition
Markov recurrence cross-checked against archived baseline gateway result.

Secondary causal diagnostic: rank hidden units by combined incoming/outgoing
normalized donor weight delta, swap top/bottom 4/8/16 units from ordinary
to branch, preserving all their input columns and output rows, output bias
unchanged. Compare deterministic random subsets of same sizes; use seed45
only as discovery (all roots evaluated). This cannot establish neural
semantic feature localization, since neuron co-adaptation and nonlinear
interactions can cause patch failures. No retraining. If single seed
effect is dominant, report not generalized.

## Follow-up after frozen interpolation discovery

Motivation: at seed44 neither ordinary nor branch solves the discovery root
reliably but their 0.5 midpoint does. Is this merely averaging proposal
distributions, or a different neural computation? Evaluate statewise
probability average and probability geometric mean (logit average) of the
same two policies, at the fixed 0.5 mixture, for all seeds and all original
roots. Episode mixture exact reference is arithmetic mean of terminal
success and entry probabilities, not action-level mixture. Midpoint not
tuned for this comparison. Use existing exact recurrence. Also report
train-only selection among {ordinary, branch, trunk/head hybrid, fixed 0.5
midpoint}, maximizing original benchmark's equal hard/moderate mixture
(.25 barrier+.25 control+.5 moderate); compare chosen model's untouched
test metrics. Because original test observations motivated follow-up,
this is descriptive out-of-sample selection audit, not fresh evidence.

## Successful-path verification and local-complementarity diagnostic

Verify midpoint's unexpected seed44 result via independent native replay
of 1,024 frozen trajectories and report sample count versus exact value.
For interpretation only, find a highest-probability successful midpoint
trajectory under horizon64 using max-product dynamic programming. Record
all elementary transitions and each donor's probability of that exact
action at the identical state, plus logit-mean. This path is descriptive,
conditioned on midpoint success, not a training example or proof of
mechanistic uniqueness. Compare segments before/after first entry into
cap10 solvable component; report both donors' log-probability deficits.
