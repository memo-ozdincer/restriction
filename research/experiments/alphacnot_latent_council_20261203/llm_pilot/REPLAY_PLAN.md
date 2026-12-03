# Bounded posthoc replay (registered before submission)
Job1474691 found a real positive-reward occurrence with declining total exact
success Q, but recurrent cross-use dot was positive on the selected witness.
Hypothesis: the observed suppression is primarily ordinary optimizer/batch
interference rather than a recurrence-specific sign reversal. To distinguish,
audit all 12 unique (training update, root, source rewarded depth) combinations
where positive correct reward advantage occurred and total Q actually dropped
by >1e-8; deduplicate identical sampled actions. For each, target is the
highest initial conditional correctness q at any *other* depth (ties by lowest
depth). No gradient-based selection. Store entire event ledger. Reconstitute
same pre-update adapter/Adam from saved tapes, actual shared full gradient,
virtual untied 4x4 source/target projection, exact root Q and exact batch Q
gradient diagnostic, actual Adam parameter displacement and its dot with
the corresponding gradients. Reproduce actual post-update logits/loss and
weights; run matched-norm Euclidean gradient displacement vs actual Adam
one-step as diagnostic, not new training. A negative total dot with positive
diagonal would support cross-recurrence interference; absent such sign reversal,
record negative finding. Counts conditional on observed total-Q loss, not
population prevalence. Same-input depth exits are not independent latent
paths. No changing task, sampling, seed, checkpoint, or optimization.
One H100 normal compute 15min, rerun only for concrete failure.
