# Balanced-history binding — discovery-motivated follow-up

## Registered hypothesis and decision (before running)

The original [history experiment](../internal_history_alchemy/README.md) used
16 of 24 bijections for training and the other 8 for held-out evaluation.
That arbitrary split unintentionally gave a memoryless policy a favorable
training shortcut (34.375% optimal expected training accuracy) and strongly
adverse held-out prior (6.25%). Final independent identity-indexed policies
nearly exactly learned that shortcut; after observing matching outcomes their
action probability nevertheless increased by about 11.8 percentage points.
They usually sampled only labels 2 and 3. Branching modestly reduced that
collapse but the split confound prevents attributing held-out gains to
better exploitation of experience.

**Hypothesis:** Removing this marginal shortcut allows the same learner to
acquire an experience-conditioned identity/outcome correspondence; if
branching genuinely helps interpret experience, it improves held-out terminal
score and direct history-binding diagnostics at matched computational slots.
The next decision is whether history branching warrants further experiments
or whether its apparent benefit was mostly reduced prior exploitation. An
identity-interface advantage without branching is representation engineering.

**Single intentional modification:** replace the arbitrary permutation split
with even versus odd permutation parity (12 each). Each split has the same
exact uniform single-label marginal and the same pairwise marginals. An agent
that ignores observations cannot exceed 25% expected reward. Two observed
distinct pairings can still permit parity-based inference on remaining labels;
we do not claim this split is fully information-equivalent after histories.
The direct one-event probe isolates the desired capability and avoids that
remaining higher-order confound. Model, terminal reward, task mechanics,
rollout sampler, optimizer, 4 paired seeds, 2000 updates, batch128, width48,
learning rate .003, and 512 evaluations per split are unchanged from the
original experiment; no full-uniform-training arm is necessary for this
controlled follow-up.

**Diagnostic only:** final weights evaluated on 512 additional fresh episodes
from the uniform full 24 permutations, plus a fixed synthetic one-event
probe. The probe gives a legitimate observed identity/outcome event, varies
its outcome to match or not match the next target while preserving other raw
fields, and reads probability of selecting the revealed identity. Matching
history makes that action certainly correct; a mismatching outcome makes it
certainly incorrect by bijectivity. Report matching and averaged mismatching
probabilities, their difference, and per identity/outcome matrix. Sample 256
independent pre/post inventory arrangements and previous targets per pair
with fixed seeds. Also report exact no-history action distribution averaged
across all four targets and all 24 inventory orders. Evaluate observed identity
coverage, frequency, mean unique values, fraction all four encountered, and
conditional accuracy for target previously observed. No labels, probe-related
rewards, history lookup or supervision in training. Final and initial probes
only; their separate inference counts are recorded.

The original native action is a slot index; the identity action is a persistent
public label. Both use raw past observations/events and equivalent information.
The history branch forks four suffixes from three shared trials, not selected
by success. Both sampler arms replay the same number of primitive slots and
use the same total model calls per update; branch samples 736 fresh actions
vs 1024 independent. See original report for limitations. All final evaluation
uses ordinary fresh independent starts, no branching. Toy symbolic environment,
not a replication of DeepMind Alchemy, not a claim about LLM RLVR.
