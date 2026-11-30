# Verified full-trajectory credit on successful failure-prefix continuations

Registered 2026-11-30 before this follow-up. Motivating observed
finding: ordinary policy and the successful previous branch-trained
policy on one mathematical presentation both execute almost perfectly
once a common necessary region is reached, but differ vastly in the
probability of getting there. Three generic credit modifications in
the first panel reproduce this type of gateway-access gain on
different seeds of the same root, but no modification is consistent
and all sacrifice held-out moderate competence. The earlier branch
trainer verifies a reconstructed full trajectory when a suffix
succeeds, but gives gradient credit only to the newly generated
suffix. Hypothesis: retrospectively validating the original prefix
could strengthen the approach to the useful region, not just the
completion policy. This is a different mechanism than adding seeds.

Use the exact previous cap-11 graph, train/test bank, native 12 actions,
600-update ordinary fork + 900-update branching continuation, same
root schedule, optimizer, model, 64-step original horizon, four
paired seeds 42–45. Compare (1) unchanged suffix-only branch trainer,
(2) suffix-only branch trainer plus verified full-path prefix credit
and (3) same full-path trainer but L2 norm match total gradient to its
own suffix-only gradient every update. No other modifications. Reuse
the reproduced ordinary control from previous panel for context, not
as primary comparison.

For every branched candidate whose concatenated prefix and suffix
independently verifies, append the archived prefix action/state
sequence with weight equal to its positive original group advantage
at suffix time zero. Failed and all-constant groups receive no new
prefix credit. This is **off-policy self-imitation of a verified
complete trajectory**, not an on-policy policy gradient; the stored
prefix comes from a historical failed rollout whose usefulness has
been demonstrated by the new suffix. No new state selection,
gateway labels, distance, proof fragments from external source or
alterations to the verifier. Prefixes come exclusively from existing
uniform failure-state reservoir.

Suffix gradients unchanged and all gradient tokens (including extra
prefix evaluations) counted. Added prefix gradient is divided by
the original active suffix-token denominator, then added to the
suffix gradient; separate norm-matched arm rescales combined gradient
to L2 norm of the original suffix gradient (skip zero-norm cases)
to distinguish credit direction from magnitude. No extra policy
sampling, no extra optimizer update, equal padded proposal budgets.
Archived prefixes may be counted more than once if multiple suffixes
prove them useful; report those gradient tokens and positive
episodes. Root-only evaluation unchanged. Primary endpoints
held-out barrier solve/entry/conditional finish by independent
seed/root, with retained ordinary control and moderate competence.
Do not tune against root340520. All held-out barrier roots belong
to one cyclic conjugacy family; no disjoint-family generalization
claim. If variants fail, report as such. No further seeds planned.
