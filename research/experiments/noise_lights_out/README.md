# Internal-noise training in Lights Out

Registered before execution. Hypothesis: post-activation noise during small-board
terminal-only RL can change extrapolation of a recurrent computation beyond
routing, on the established Lights Out puzzle. The success criterion is every
lamp off under the orthogonal-neighbor press rule. No labels, partial rewards,
distance or witness hints. Unlike corridors, a locally correct press does not
independently advance progress: all presses interact over GF(2).

Train on alternating 2×2 and 2×3 boards. Uniform random hidden press mask applied
to all-off board samples uniformly over solvable configurations. Network sees
only initial lamps and adjacency. All presses sampled jointly, independent
Bernoulli conditional on the final hidden grid. Shared local message-passing tanh
recurrence, original corridor-style Adam and centered terminal REINFORCE. Six
active recurrent ticks per training forward; four initializations 42–45. Compare
ordinary, hidden post-tanh noise sigma .1, and exactly behavior-matched
clean-Jacobian output-control as in the corridor localization panel. All
arms compute clean and treatment forwards, only one backward; equal compute
for fixed vs noise vs matched. A common ordinary prefix of 100 updates.
Expected 2,000 updates initial pilot, 24 boards ×16 rollouts, 12 channels.
Ordinary must improve materially on training-sized independent boards for
an extrapolation comparison to be scientifically useful. Qualification
will be reported; zero-signal or near-chance training is a meaningful
negative feasibility finding, not evidence for generalization.

Evaluation noise-free across all arms. Same geometry, unseen rectangles 2×4,
2×5, 2×7, 3×3, 3×4, 4×4; sweep from 3,6,12,18,32 recurrent ticks. Exact
probability sums independent-Bernoulli mass over every solution obtained
from a known generating witness plus an independently computed nullspace.
The witness and nullspace only used to verify and evaluate, never training.
Sampled decisions independently replayed using scalar board physics. A larger
board has lower chance completion and more constraints; lower whole-board
success alone does not show poorer local reasoning, so also report expected
fraction of lamps off and sampled satisfied-board counts. The challenge is
not to beat an algebraic solver. No claims of new mathematical algorithms
without further mechanism analysis.

## Qualification (post-smoke; before paired panel)

One fixed seed 42 established meaningful but limited learning: exact heldout
2×2 .3670 and 2×3 .1523 at 6 ticks vs both random .0625. Improvement largely
plateaus by update400; heldout 2×4 .01474, 3×3 .03122. Bigger geometries mostly
near floor, hence panel is a useful **harder-domain negative/floor control**,
not yet a competent algorithm extrapolation setting. Retain exact registered
budget and interpret null result accordingly. See qualification.json.

Three tests passed (exhaustive independent verifier and mass 2×2/2×3/3×3,
finite differences, budget/behavior matched control). Reproduce qualification
with `OPENBLAS_NUM_THREADS=1 python run.py --mode fixed --seed 42 --out qualification.json`.

## Frozen exhaustive audit after cross-domain panel

`exhaustive_audit.py` enumerates **every unique solvable configuration** of
2×2, 2×3, 2×4, 2×5, 3×3, then computes exact joint independent-Bernoulli
success and scalar-replayed greedy success for all 12 final policies at
6/18/32 ticks. No new optimization, checkpoint selection or intervention.
The original evaluation reports exact *conditional probability* on each
of 256 sampled boards, averaged over a finite bank; the full-state audit
removes that finite-bank sampling variation. Each solvable configuration
has equally many generating witnesses because the toggle map is linear.

Example: seed43, six ticks, exhaustive uniform exact success and number
of distinct configurations solved greedily:
- 2×2: fixed 37.48% (6/16), hidden 57.46% (8/16), matched 80.29% (14/16).
- 2×3: fixed 12.50% (2/16), hidden 73.51% (12/16), matched 74.56% (12/16).
- 2×5: hidden 5.01%, not the original finite-bank 6.94%; longer inference
  declines to 3.14% (18 ticks) and 2.12% (32 ticks).

Thus the native improvement of the exceptional seed is not a sampling
artifact, but the strongest training geometry has only 16 distinct
solvable configurations. It does not establish a generalizable Lights Out
algorithm. The behavior-matched arm performs better on native geometries
and generally retains competence longer. Larger geometries remain mostly
near floor. Reproduce from this directory:
`OPENBLAS_NUM_THREADS=1 python exhaustive_audit.py`.
