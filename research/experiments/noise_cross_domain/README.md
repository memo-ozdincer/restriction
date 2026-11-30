# Binary carry extrapolation under terminal-only RL

## Registered hypothesis (before experiments)

The corridor result motivates a cross-domain question: does stochastic hidden-state
noise during training yield computations that remain useful at more iterations
than seen in training? Exact binary carry-out is a useful discriminator because it
has both propagation and overwrite, rather than merely goal-signal transport.
This is one bit of arithmetic, not general addition or mathematical reasoning.

Agent sees two little-endian bit strings and an initial carry bit, and samples
one binary answer: does the sum overflow the input word width? Reward 1 iff
integer arithmetic confirms the answer; no per-bit carry targets, supervised
cross entropy, shaping or learned judges. A directed local tied tanh recurrence
reads only raw operand bits, boundary indicator and initial carry at the first
node. Locality and weight sharing are architectural priors shared in all arms.

Train five-bit operands plus a carry-in node at six computation ticks, sufficient
to reach every bit from its predecessor. Generate carry propagation lengths
uniformly from zero through width, and a balanced random final answer; for
a length shorter than width impose a decisive equal-bit pair and a
more-significant mixed-bit run, with lower bits uniformly random. For all
mixed bits, random initial carry provides answer. No generated lag or answer
is provided to the policy. The arithmetic verifier recomputes correctness
using the actual sum, checking the generator's logic. Evaluation includes
fresh width-five draws (finite support overlap possible), longer widths
8, 16, 32, and all-propagate stress; compute ticks up to 64. Also evaluate
ordinary uniformly random operands: stress bank is deliberately not natural
random arithmetic. Results on longer-than-receptive-field examples at six
ticks are diagnostic, not fair failures. Exact accuracy is averaged policy
probability of the verified answer; independently sampled correct counts also
recorded.

Terminal-only within-instance group-centered REINFORCE, Adam, shared
initialization/tasks/action uniform streams across arms. Fixed six ticks per
rollout, no hidden perturbation at evaluation. Ordinary common prefix first
100 updates, then fixed, hidden noise sigma=.03/.10/.30, and final-logit
noise control calibrated approximately to hidden-noise-induced final logit
variance. Extra clean/noisy calibration evaluation charged uniformly across
arms. Main positive contrast is noise vs fixed on longer width and tick sweeps;
do not claim novelty, or that extra inference calls are free. Four paired
seeds 42-45 and 1,000 training updates; local smoke qualifies baseline
competence before full panel.

### Pre-treatment smoke calibration and final protocol

Ordinary-only local smoke qualified learning: seed 42 at 600 updates gave
99.7% exact width-five native performance, 99.8% width-eight at 48 ticks,
96.7% width-sixteen and 71.9% width-32; all-propagate width-32 remained
near chance. The four ordinary seeds had mixed competence at 100 updates
(72–81%), but all achieved 97–99% native at 400 updates on 128 fresh
draws (finite support). Before running any treatment, the common prefix
was therefore increased from 100 to **400 updates** to discriminate
post-competence algorithmic extrapolation more cleanly. Final default
total is 1,000 updates, intervention last 600. No treatment smoke results
used to select settings. Six unit tests pass (exact independent verifier,
no label leak, causal receptive field, finite-difference BPTT with and
without noise, paired random streams and compute, actual terminal score).
