# Sliding-tile terminal RL: hidden-noise transfer

## Registered hypothesis (before smoke)

The standard 2×3 sliding-tile puzzle tests whether hidden-state noise
changes the useful recurrent-computation depth of an actual native
multi-decision puzzle policy, rather than a binary endpoint readout.
All models use the same legal primitive blank moves, exact goal equality,
binary terminal solution reward, and ordinary six-tick recurrence.
No rewards for distance, matching tiles, or choosing shortest paths.

Exhaustive BFS enumerates the 360 solvable 2×3 configurations for
diagnostics and the fixed task distribution. Train from uniformly sampled
distance strata 1–6, without giving states their distance or solutions.
Evaluate exact finite-horizon policy success over all states at distances
1–6, 7–12, and 13–21. The final state families are excluded from initial
training; they may be visited during training rollouts, so do not call
them entirely unseen. Hold horizon 12 primary; 24 moves diagnostic.
The policy sees current tile and goal positions via raw signed
row/column displacements, blank marker, and row/column position;
these representations preserve task facts and do not specify a move,
but supply an architectural inductive bias. Shared directional grid
recurrence; four action logits masked only for legality; no solver-
guided action pruning. 3×3 is an optional secondary diagnostic if
supported; no claim of changing the grid dynamics.

Compare ordinary fixed-six, hidden noise sigma .1/.3, and a logit-noise
control calibrated once on a common ordinary checkpoint. Every arm
uses identical paired random state/action streams; each also consumes
the same hidden-noise draw stream. All training actions execute fixed
horizon with absorbing solved state and exactly matched padded forward/
backward recurrent work. Group-centered terminal REINFORCE, Adam,
no per-action shaping. No noise in evaluation. Test at ticks 3/6/9/12/18.
Register a common ordinary prefix (provisionally 400 updates of 1000)
and qualify ordinary learning locally before any treatment execution.
If ordinary policy remains near random or ceiling on harder states,
report qualification failure rather than claim an extrapolation effect.

### Baseline qualification and final plan

Ordinary-only local smoke seed42 after 450 updates: exact mean native
success 99.6% for depth1–6, 25.9% depth7–12. Independent seed43–45
after 401 updates: 99.2/99.9/98.5% depth1–6, 25.5/32.8/20.9%
depth7–12. This establishes native competence with substantial harder-
start headroom before any treatment. Keep the preregistered 400-update
common prefix and 1,000 total updates. Six unit tests pass, including
all 360 states/transition exact replay, masked legality, finite-difference
BPTT under noise, paired compute/streams, and reachability bound.

Final four arms × four seeds = sixteen runs. No 3×3 inference included in
this panel because the 2×3 evidence is sufficient for the registered
question and topology transfer adds a new factor. Distances 13–21
are impossible within 12 primitive moves and meaningful only at the
24-move diagnostic horizon. Distances 7–12 at 12 moves are the primary
native-action extrapolation outcome; tick sweep at each horizon separates
training and inference computation. Evaluation uses exact absorbing Markov
recurrence over all solvable states, not Monte Carlo. Every rewarded
training path is independently replayed using Python tuple moves.
Calibration at checkpoint approximates induced pairwise legal margin
variance (sigma=.1 arm); not an exact distribution match. Actual active
action counts differ because success terminates logical action credit;
all arms match padded forward/backward work (including absorbed states).
