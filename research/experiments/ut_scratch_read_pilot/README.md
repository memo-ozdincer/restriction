# Self-directed read cursor: terminal RL learns its own schedule?

## Preregistered exploratory hypothesis (after UT wrapper diagnostic)

The previous global looped Transformer learned every primitive and nearly every
short S3 word following CE fallback, but could not execute 32-command words;
its own frozen four-command solver, externally scheduled, solved 252/288
(frozen) and 229/288 (noise suffix) on the same bank. Randomized horizons
stabilized mostly incorrect answers. This reveals accessible local skill and
missing orchestration. A generic memory-read/scratch affordance might let an
agent *learn* the schedule under terminal reward, without requiring a preset
serial execution order or primitive-transition labels.

Counterhypothesis: the address prior or terminal-credit assignment is still
insufficient, or soft/global attention was not the bottleneck. Neither a
given instruction pointer nor a deliberately enforced read order is allowed.
This is a controller prior, not proof of a novel architecture or an impartial
comparison to all Universal Transformers.

## Interface and architecture

Exactly the same two noncommuting transposition commands over three start
symbols and final exact answer as the previous experiment. Input consists of
immutable command tokens plus EOS marker, initial symbol initializes neural
scratch. The model reads memory and updates a recurrent 16-dimensional GRU
scratch each loop, without seeing target, true intermediate values or
execution order labels. Read attention over **all** command+EOS addresses is
computed from scratch query-key similarity and a Gaussian relative-location
score centered at the previous read address + a learned scratch-dependent
offset. Initial previous address is learned from initial-symbol scratch.
The Gaussian scale is learned. A new cursor is actual sampled read position
(hard) or attention-weighted position (soft). Relative addressing is a strong,
deliberate architecture prior: no hardcoded +1, no lower/upper jump
restriction, no rule enforcing one fresh token per loop, no read mask, no
forced EOS stopping. The model can repeat, skip, reverse, or jump. Address
read choice and scratch computation are trained jointly and not supervised.
The hard controller performs one discrete memory read per tick; the soft
controller consumes a weighted read. EOS semantics must be learned.

Both variants have identical trainable parameterization. Both compute all
address logits every tick and generate/consume matched independent read and
answer randomness. Hard read REINFORCE adds all address log probabilities to
terminal-answer log probability with group-centered terminal advantages.
Soft read receives ordinary BPTT via differentiable attention. No noise,
no process reward, no external script choosing reads. Inference freezes
weights, deterministic argmax hard addresses; expected final-symbol score is
conditional on this deterministic read policy, *not* integration over sampled
read trajectories. Soft uses original weights. Log actual read traces and
deviation from serial scan (diagnostic only).

## Registered panel

- Seeds 100,101 (first two original seed IDs, no outcome selection), H=16,
  Adam .003, clip 1.0. Same exact command generator/terminal verifier,
  24 tasks x 8 candidate rollouts, six recurrent ticks, 1800 updates;
  same width curriculum 1 to4 as original UT.
- Train hard and soft RL from scratch, same initial states/task/action
  streams. Qualification on exhaustive native lengths1–4: >=95% expected,
  all six primitive greedy correct. Archive every endpoint.
- If fewer than one seed in either RL mode qualifies, separately run
  terminal-label CE with soft reads from both seeds. If native CE qualifies,
  fork the exact common checkpoint+Adam into hard and soft terminal-only
  RL suffixes (800 steps each) and frozen soft/hard read controls (hard
  conversion may independently fail qualification). Report as CE->RL, never
  RL from scratch. Same word distributions and read/answer draws in forks.
- Test length 6,8,16,32 at registered 2n and 4n ticks, random uniform input
  and same-multiset/different-answer pairs (identical bank as previous UT;
  96 examples or pairs per length), plus six-tick native. No selection.
- For every endpoint, log deterministic read indices for the first three
  examples of width32 bank through 64 loops and final predictions, true
  outputs; independent oracle and accounting. A learned constant cursor jump
  is an interesting discovered schedule; a near-perfect long result with
  bad reads could reflect finite group algebra shortcut. Mere final-score
  improvement does not prove a general interpreter.

## Decision and constraints

The previous UT architecture is a historical reference only (not a matched
parameter/compute-controlled arm). Soft vs hard comparisons within this
architecture match parameters, recurrent updates, task/answer draws,
memory-read logits and terminal correctness. Actual FLOP costs differ
because hard read vs differentiable attention and score-function gradients
are not identical. Report node/pair/cursor tick counts; do not claim equal
wall time. The exact same native/held-out banks can compare previous UT and
controller descriptively.

If a learned controller solves long order-contrast pairs where UT fails,
inspect the read trace and determine whether behavior is self-discovered
scheduling. If not, no automatic retries or architecture shopping. The
cursor address prior can specifically aid sequential instruction tasks
and this has no claimed transfer to arbitrary computation structure.
