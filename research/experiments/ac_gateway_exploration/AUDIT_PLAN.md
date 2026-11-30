# Post-result route audit registered 2026-11-30

The temperature intervention recovered near-certain success on the same
held-out root340520 that yielded the earlier branch result, in three
distinct seeds, while largely failing the other held-out barrier roots.
Question: does this reproduce the same mathematical approach (same
dominant first low-component state and same transition), or discover
other gateway routes? This is a descriptive mechanistic analysis of
observed successful cases, not an independent test of intervention
selection or a new training run.

For all seeds/modes, report exact H64 entry, terminal hit and
completion conditional on entry from the already-completed DP grid.
For each final policy with >50% terminal success on root340520, and
the seed44 constant policy before ordinary specialization, decompose
exact successful probability by first low-component entry edge.
Compare the historical seed45 ordinary and branching policies on the
same root. Use all native states and policy weights, no model
updates or data selection for training. Also independently replay
all stored example paths, and fresh frozen-policy root evaluations
under native verifier. Keep test-only outcomes out of training.
