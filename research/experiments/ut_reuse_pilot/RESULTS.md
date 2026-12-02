# Competent looped Transformer: short composition is not reusable execution

## Summary

The 2,421-parameter global self-attention learner **did not learn a general
interpreter** from terminal RL. None of four ordinary RL initializations
qualified at native lengths1–4. In the predeclared fallback, three of four
terminal-label CE learners mastered native words; those three then received
only terminal-reward RL in four identical-budget continuations.

Noise preserves the short-word behavior and gives a modest extrapolation
gain at six and eight commands. No arm reliably executes 16 or 32 commands.
Randomized loop horizons substantially reduce later drift, but the answers
they stabilize are frequently wrong. Externally scheduling the very same
frozen model to apply short compositions one at a time solves most long
words; this is a strong behavioral distinction between knowing reusable
pieces of the computation and *internally* orchestrating their use.

These are exploratory seed-conditioned outcomes, not estimates of general
Transformer performance, a novelty claim, or evidence of RL-only competence
from initialization. This is one fixed architecture/optimizer and a small
finite algebra. No upstream paper was reproduced.

## Qualification

Exhaustive native length1–4 bank: 90 distinct inputs, including all six
primitive transitions. Values expected whole-word exact correctness, %.

| Prefix objective | Seed | Exact | Greedy | Primitive | Qualified |
|---|---:|---:|---:|---:|---|
| RL | 100 | 48.89 | 44/90 | 6/6 | no |
| RL | 101 | 39.90 | 36/90 | 4/6 | no |
| RL | 102 | 40.00 | 36/90 | 4/6 | no |
| RL | 103 | 42.22 | 38/90 | 5/6 | no |
| CE | 100 | 73.27 | 66/90 | 6/6 | no |
| CE | 101 | 99.97 | 90/90 | 6/6 | yes |
| CE | 102 | 99.16 | 89/90 | 6/6 | yes |
| CE | 103 | 97.63 | 89/90 | 6/6 | yes |

CE fallback obeys the predeclared trigger (<2 RL qualified); no selection
from held-out data. The three qualifying prefixes all start with excellent
native competence and no long-word generalization. All checkpoints saved.

## Native and extrapolation accuracy

Mean clean expected final-symbol correctness over the same three qualified
seeds. Evaluation words length n at 2n ticks except native (six ticks).
Test inputs shared across seeds, 96 random draws per OOD length.

| CE prefix → branch | Native1–4 | 6 cmd | 8 cmd | 16 cmd | 32 cmd |
|---|---:|---:|---:|---:|---:|
| Frozen | 98.92 | 44.81 | 38.16 | 34.69 | 34.85 |
| Ordinary | 90.44 | 49.31 | 40.23 | 37.74 | 34.15 |
| Gaussian .3 | **97.85** | 58.60 | **50.15** | 34.13 | 36.16 |
| Random horizons | 83.59 | 58.50 | 47.42 | 34.67 | 33.11 |
| Gaussian + horizons | 89.35 | **60.81** | 48.40 | 32.59 | 34.11 |

At 4n loops, 16-command all-arm exact expected is 32.3–36.0%; length32
is 33.5–35.7%. Thus no hidden long-loop rescue. Ordinary continuation
retains all primitive transitions but two seeds no longer meet native
qualification. All three noise suffixes retain native qualification.
The three-way random-guess chance is 33.3%; start symbol uniform and
every composition a bijection, so output classes balanced in expectation.

## Composition and order-sensitive controls

For each pair of words, initial symbol and command multiset match but true
answers differ. An order-blind bag-of-symbols rule cannot succeed on both.
At 2n ticks, aggregate counts across 288 policy/word pairs:

| Branch | 6 cmd both correct | 8 cmd | 16 cmd | 32 cmd |
|---|---:|---:|---:|---:|
| Frozen | 58 | 42 | 18 | 21 |
| Ordinary | 96 | 33 | 22 | 11 |
| Gaussian | 99 | 49 | 22 | 24 |
| Random horizons | 97 | 45 | 29 | 15 |
| Gaussian+horizons | 108 | 53 | 21 | 15 |

Short order-sensitive improvement is real, but not broad deep reuse.
These pair counts are not independent because the bank is shared across
models.

Separate each six-command word into two three-command words and provide
the true initial symbol of each independently. Conditional direct
concatenation correctness among cases where the model solves both halves:

| Branch | Concatenation correct / both halves correct |
|---|---:|
| Frozen | 132/288 (45.8%) |
| Ordinary | 136/232 (58.6%) |
| Gaussian | 172/288 (59.7%) |
| Random horizons | 140/234 (59.8%) |
| Gaussian+horizons | 171/268 (63.8%) |

Because qualification is branch-dependent, compare counts and denominators,
not only conditional percentages. Longer 4+4 and 8+8 compositions likewise
remain weak (all raw rows available).

## Randomized horizons stabilize incorrect answers

Count random held-out examples whose greedy answer is correct at 2n ticks,
but becomes incorrect at 4n ticks. This is not time-to-persistent-correctness
over every tick; it is a prespecified two-horizon diagnostic.

| Branch | 16 cmd lost / initially correct | 32 cmd lost / initially correct |
|---|---:|---:|
| Frozen | 39/98 | 28/101 |
| Ordinary | 48/107 | 26/98 |
| Gaussian | 33/98 | 29/104 |
| Random horizons | 8/101 | 2/98 |
| Gaussian+horizons | 6/93 | 0/97 |

The combined arm has zero late loss at length32 but only 98/288 correct
at 128 ticks. Retention of answers is not algorithmic execution. Native
competence and retention should both be measured, alongside reuse.

## Frozen chunk-orchestration diagnostic

Registered in [DIAGNOSTIC.md](DIAGNOSTIC.md) after seeing partial matched
outcomes and before retrieving final weights. Each call processes four
commands at a time and feeds its predicted symbol into the next call.
There is no oracle answer input. It imposes the execution order externally
and does not count as an unassisted result, a learned interpreter, or a
training intervention.

| Branch | 32 cmd direct (128 ticks) | 32 cmd external 4-command chunks (6 ticks/chunk) |
|---|---:|---:|
| Frozen | 97/288 | **252/288** |
| Ordinary | 104/288 | 148/288 |
| Gaussian | 96/288 | **229/288** |
| Random horizons | 98/288 | 117/288 |
| Gaussian+horizons | 98/288 | 161/288 |

External 4-command wrapper is exact on every intermediate chunk output
for 252/288 frozen and 226/288 Gaussian. Thus not merely terminal
cancellation of errors. At length16, respective frozen/fixed/noise
direct 97/95/99 vs chunked 275/193/261, all out of288. All one- and
two-command chunks are correct across frozen/fixed/noise seeds in both
banks (primitive correctness implies the one-command result).

At length32 external width4 uses 240 node-ticks and 1200 attention-pair
ticks per word; direct 128-tick length33 sequence uses 4224 and 139392.
The wrapper is a strong scheduling upper bound, not compute-equated to
native evaluation. It makes the key distinction: the local transformations
are accessible, yet the ordinary global loop doesn't invoke them
successively on the proper pieces.

## Accounting and verification

Trillium CPU job 3000387, def-zhijing compute, tri0203, 192 allocated CPUs,
elapsed 71 seconds; all eight prefix records and twelve qualifying
suffixes completed, exit0. Remote run directory
`/scratch/memoozd/rrl/ut-reuse-pilot-20261202-01`.
Snapshot source hashes verified before submission, output SHA256 manifest
reconciled after retrieval. Independent terminal checker, oracle test,
differentiation and identical-trajectory unit tests pass
([batch log](3000387.log)). PyTorch2.14.1/NumPy2.4.2.

All four suffix arms use exactly 2400 total updates (800 per seed),
460800 sampled answer proposals, 9692928 node-ticks and 37539072
attention-pair ticks, including the randomized-horizon arms. Counters
measure forward unroll exposure; all training updates backpropagate
the same graph. Common checkpoint+Adam digest and exact task and action
RNG hashes validated within every fork. Mixed groups ordinary2407,
noise6924, horizons3558, combined9575.

[Independent NumPy replay](audit.py) independently reconstructs oracle,
attention, recurrence, and evaluation banks. 305 scored panels checked,
all bank hashes and matched-training counts equal, 302 panels exactly
match integer counts. Three discrepancies occurred at the 128-tick
length32 horizon for frozen102, fixed102, frozen103, at most 2 greedy
or pair counts per bank. Maximum expected probability discrepancy 1.473
percentage points at 128 ticks, 0.194 pp below 128 ticks. Horizon-only
and combined have much smaller maximum discrepancies (0.00123, 0.00325
pp respectively), consistent with but not proving greater numerical
stability. Do not substitute independent replays for reported PyTorch
primary endpoints. All exact discrepancies preserved in
[audit.json](audit.json), no tolerance silently relaxed.

## Decision and council critique

The initial hypothesis succeeds modestly at near extrapolation but fails
for genuine deep execution. The wrapper demonstrates the failure is not
simply lack of all necessary short computation capabilities. More
regularization, larger native horizons or more seeds are not the next
discriminating experiment. Need learn to schedule computations, or choose
a new architecture that admits this.

**Proposed generic trainable read-state interface:** fixed immutable
input-token memory plus one/few recurrent scratch tokens. At each loop,
query attention over *all* memory tokens; no execution-pointer input,
no successor mask, no rule prescribing order, and no intermediate targets.
Compare learned soft read vs categorical hard read (REINFORCE on read
choices and final answer) vs the original global UT and a hard-coded
serial wrapper as diagnostic. Allow rereads, skips, arbitrary reordering.
Use identical terminal verifier and controlled node-/pair-tick counts;
report actual per-read FLOPs and sampled policy actions to avoid
mistaking cheaper architecture for a learning effect. Learn read address,
scratch transformation and final answer together.

Potential failure: the scratch architecture might merely reduce whole
sequence interference; soft vs hard attention and no-scratch controls
are required. If we provide a positional increment rule, force exactly
one fresh token per loop, or feed the oracle pointer, the experiment
collapses to teaching the serial algorithm. A single scratch slot is
already a human architectural prior and must be disclosed. Conversely,
unconstrained read actions could make the reward signal too sparse;
a prespecified primitive acquisition gate and a CE-prefix fallback
separate this failure from failure of reuse. Counterfactual same-multiset
words and randomly placed instruction records with explicitly presented
IDs (not identity of the next read) can punish rote scan shortcuts.
The latter has graph semantics in input but not an architecture-provided
edge list or path. Generalization from short words may still exploit the
small finite algebra rather than simulate a serial execution; vary
operation tables, cardinalities, and command order only after
baseline behavior justifies the additional complexity.

No new training launched in this follow-up.
