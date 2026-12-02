# Looped Transformer: learning to reuse noncommuting transformations

## Preregistered exploratory hypothesis (before cluster launch)
A recurrent self-attentive network already competent on every primitive
transition and short compositions may nevertheless fail to reuse the
transformations in deeper compositions. Terminal-only RL with perturbations
or variable loop horizons might preserve native competence while improving
longer mixed-command execution. Such a result would not require new
mathematical facts, supplied dependency edges, or intermediate labels.

Counterhypothesis: generalization needs an execution schedule/attention bias,
not stability. Noise may preserve a final correct answer without unlocking
new compositions; or ordinary training may already solve this system.

## Environment
Three values 0,1,2; two noncommuting unary permutations A=(0 1), B=(1 2).
Input `[start value, command_1,...,command_n]`; output the resulting symbol
under sequential application. The transformer sees only tokens, with full
attention and shared relative positional bias. No causal/dependency mask,
no instruction-pointer labels, no step targets. Exact verifier is independent
permutation application, terminal scalar reward 1 iff final categorical
sample equals exact output. Input recall and tied pre/post-norm recurrence are
fixed architecture choices across arms; no step embedding, no halting head.

The S3 algebra is small, and all compositions can be summarized by a group
product, so this does not prove discovery of a sequential interpreter. The
same-multiset/different-output test prevents pure bag-of-commands shortcuts
but not other compact algebraic shortcuts. All comparisons use exact same
architecture, format, optimizer and task banks. Strong ordinary baseline and
frozen checkpoint included. The pilot is not a novelty or literature claim:
related in-context Mealy-machine and state reuse work is acknowledged.

## Spec
- Random seeds 100–103, H=16, heads=2, FF=32, clipped signed relative position
  bias ±8, all-to-all attention, explicit immutable input recall each loop.
  State bounded by output layer normalization; no fixed positional embeddings.
- Ordinary RL prefix 1800 updates. Width 1–4 uniform on a growing curriculum
  (first 300 updates only length1; then lengths1–2 until 600; lengths1–3 until
  900; rest lengths1–4). 24 tasks/update, 8 independent sampled actions per
  task, group-mean-centered policy advantage, Adam lr 0.003 and grad clip 1.
  Fixed 6 loops.
- Qualification at six loops: on exhaustive lengths1–4 (90 inputs), expected
  correctness ≥95%, every one-command primitive (all six start/operator
  pairs) greedy correct. Count failures and retain all endpoints. No model
  selection from held-out tests. If fewer than 2 RL seeds qualify, run same
  four seeds with terminal-label CE prefix as a separately labeled fallback
  and then fork into RL; explicitly not evidence of RL from scratch.
- For each qualifying prefix fork exact state dict, Adam state, RNG streams
  into 800-update suffixes: ordinary six loops/no perturbation; Gaussian
  six loops/additive iid N(0,0.3²) after recurrent state; horizon randomized
  with 4 and 8 iterations (one random swap per successive pair of updates;
  exact equal update-loop total; a shared randomly chosen word length is
  held for both updates of each pair in all four arms, so total node- and
  pair-ticks are exactly matched); combined noise+horizon. All
  train on identical width1–4 task banks, same action draws, perturbation
  RNG independent. Fixed horizon arms consume matched perturbation draws.
  Suffixes all use terminal RL, including fallback; frozen controls unchanged.
- Clean evaluation on exhaustive native set; independent natural held-out
  lengths 6,8,16,32 with 96 examples/length and horizons 6,2n,4n. Report greedy
  exact, expected correctness, input/output bank hashes; no checkpoint search.
- Reusability battery: generate pairs of words with same start and command
  multiset, same length, *different answers*, rejection by exact verifier only
  at evaluation. Both-correct accuracy on 96 such pairs per length. This
  directly attacks order-blind shortcuts. Independently compute outputs at
  each horizon, and fraction of examples correct at 2n but wrong at 4n.
- Novel suffix composition: sample a word U of length 3 and V of length 3.
  Separately evaluate U from start x, and V from the **true** U(x), then their
  concatenation from x. Record accuracy on concatenation conditional on both
  components greedy correct; use paired task bank and no extra supervision.
  Additional U+V lengths 4+4 and 8+8. This is not an internal state transplant:
  it measures behavioral compositional reuse, with qualification and separate
  competence of parts, not a mechanistic causal claim.

## Decision
If at least one competent branch gives meaningful improvement on order-sensitive
and joint composition scores while preserving native accuracy, investigate
attention/state dynamics and architectural scaling. If only retention improves,
focus on structure/access rather than noise. If all fail, report that native
primitive competence was insufficient or acquisition bottleneck dominated;
no automatic scale-up. No rerun for significance. All test banks are generated
from fixed independent seeds, never reused in training.
