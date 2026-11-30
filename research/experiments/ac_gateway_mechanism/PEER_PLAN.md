# Registered complementary-lineage successful snapshot experiment

The original branch intervention and later credit experiments discover good
gate-access behavior in some independent seeds but not consistently.
This motivates the hypothesis that lineages encounter complementary native
training states and a learner may benefit from practicing their continuations.
We do not expose a held-out state, a gateway, a route score, a preferred move
or a completion. Snapshot eligibility requires only an independently verified
terminal success, not novelty or mathematical properties. This is an
experiential RL curriculum, not off-policy imitation.

Keep exact original graph, verifier, baseline objective, model and Adam,
600 ordinary common updates, paired seeds42–45, 900 continuation updates,
8 groups of 32, H64, root schedule. One fixed bank acquisition round:
256 frozen ordinary common policy episodes for each of 38 training roots,
per seed, with every accepted episode independently replayed. From
each successful trajectory of length >=2, choose exactly one random
positive-depth nonterminal native snapshot; store source seed, root,
prefix and verified terminal suffix as audit provenance. Suffix is not
shown to learner. No held-out rollouts in the bank. Positive-depth starts
train suffixes only, with residual horizon 64-depth, verify full original
prefix + fresh suffix.

Fork three intervention arms:
- own-matched: half groups selected for restores, own seed's bank.
- peer-matched: exactly same roots/depth choices and number of available
  snapshots, from union of other seeds' banks. Per root/depth randomly
  downsample both banks to smaller count. If overlap empty, both fall back
  to ordinary. No success-rate/distance weighting.
- peer-available: same rule as peer-matched on overlapping root/depth;
  if root has no matched bank, uniformly sample from available peer
  bank (one source snapshot per eligible group), or root fallback if empty.
  Explicitly does not match reset count in unsupported roots, tests
  coverage extension rather than identity alone.

Compare original ordinary continuation on same fork plus a budget
control with extra ordinary updates equal to the number of source bank
padded slots amortized per learner (round up to whole update; report
difference). All branch arms receive equal 900 training updates, same
source bank collection; source generation interactions added, actual
active proposal counters, restored prefix counts recorded. Population
shares banks once; amortized source generation charged once per policy,
not each peer bank separately. No additional source or destination data
chosen based on held-out outcomes. Count per-root/depth support and
source policy contributions. Use identical deterministic depth and
bank-index draws in matched arms. Evaluate unchanged ordinary roots
native verifier, exact finite horizon success and low-cap entry vs
completion across all held-out roots as offline assessment. Broad
improvement across seeds would motivate followup; seed-specific win or
assistance-only improvement does not establish reliable mechanism.

Motivating evidence: previous PCGrad sweep degraded heldout despite
substantial root gradient conflict; original branching and independent
credit variants sometimes produce spectacular same-gateway behavior.
Population sharing tests complementary discovery without prescribing
the path. This design conditions on successes, unlike blind failed-state
branching, and does not claim to preserve identical start distribution.
