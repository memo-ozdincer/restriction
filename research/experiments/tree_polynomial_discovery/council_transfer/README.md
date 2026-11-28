# Frozen cross-objective/topology audit

Hypothesis: the search-useful frozen proposer may carry information
that generalizes to a different mathematical objective, rather than
only a degree distribution aligned with its original local optimizer.

Test both raw-single-CEM n56 training targets i27 and i28, both saved
seeds 42/43; freeze weights. For each use original code, shuffled
Prüfer positions (same per-label degrees, altered topology), and
actual graph relabeling (same topology, re-encode). Uniform starts
are independent control. Cross both target indices with three
terminal score choices for the identical single-deletion optimizer:
raw, normalized, binary (score-blind until success, random ties).
No updates, no analytic witness. Each run uses exactly 262144 verifier
calls, max 10 accepted swaps and 500 checks per start; paired source
streams and independent transform/search RNGs. Actual start counts
can differ. Binary is a separate optimizer diagnostic, not ordinary
RL training. Record successful candidate and endpoint counts, unique
isomorphism classes, first hit, initial alpha/raw/normalized stats.
Stop at first hit within each episode? No: original local search
continues under same rules; binary cannot accept a failed candidate
after a hit. Compare exact total queries, not an equal endpoint count.
Two saved seeds, 84 runs (72 learned +12 uniform), 22,020,096 calls.
This is diagnostic, not a claim that degree shuffling matches all
initial statistics or that cross-index transfer proves general math.
No more compute merely for statistical polishing.

Submitted on Trillium as job 2963436, def-zhijing/debug, 192 CPUs,
15-minute limit. Remote snapshot /scratch/memoozd/rrl/tree-transfer-20261128-3ab593a.
All ten input/source checksums matched before submission.

## Completed result

Job 2963436 completed exit 0 in 80s; all 84 runs, 22,020,096 calls,
output checksums and frozen source hashes verified. Saved best and
successful objects independently replayed using separate integer DP.
Two seeds pooled, 524288 verifier calls per cell, endpoint counts:

| Frozen source | Target | Optimizer | Original | Relabeled | Degree-preserving shuffle |
|---|---|---|---:|---:|---:|
| i28 | i28 | raw | 144 | 145 | 164 |
| i27 | i28 | raw | 72 | 76 | 62 |
| i28 | i28 | normalized | 74 | 75 | 55 |
| i27 | i28 | normalized | 216 | 202 | 197 |
| i28 | i27 | any | 0 | 0 | 0 |
| i27 | i27 | any | 0 | 0 | 0 |

Uniform starts zero in all 12 runs. Binary optimizer produces one
endpoint (27 positive candidate checks) with i28 relabeled proposer,
all other binary cells zero. No target27 hit under any configuration.
Strong raw i28 advantage survives shuffling and relabeling; no evidence
learned adjacency arrangement is necessary. Learned degree/multiplicity
distribution is useful, and compatible with normalized local search
despite raw training. Surprisingly the failing i27 learner enables
normalized i28 search better than i28-trained proposer. This is
one-way transfer to easier target, not discovery of the hard target.
It survives shuffle; no evidence of sophisticated structural knowledge.
Do not claim exact sufficiency of degree statistics for all possible
solvers or that no latent topology exists. The proposed strong test
(i28->i27) is negative. Stop this branch rather than scale same
experiment. Program-level construction remains a distinct research
question, not supported by this audit.
