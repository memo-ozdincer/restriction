# Snapshot reuse transfer: Boolean expression evaluation

## Registered hypothesis (before any smoke/training)

The exceptional corridor policy suggests that reusing live intermediate
computations may alter which iterative algorithm terminal-only RL acquires.
We test whether this effect survives a change from geometric reachability
to symbolic mathematical computation: exact evaluation of nested Boolean
expressions (AND, OR, XOR). Unlike a corridor goal marker, relevant values
must combine according to the local operation. Pure noise already has a
separate arithmetic carry experiment; here the primary contrast is
same-observation snapshots versus independent noise.

The agent observes a randomly relabeled directed expression tree with
raw operation/leaf indicators. Its tied recurrent node update has access
to child states and its own state; a scalar root readout defines a binary
action. No truth labels for intermediate expressions, no explicit
symbolic calculator, no supervised or process losses. The exact terminal
verifier evaluates the expression using independent scalar Boolean
semantics. The shared graph-local recurrence and root readout are
architectural priors shared by every arm.

Training samples random complete binary expressions of depth 1–3 with
independently generated leaves/operators; batch generator balances the
two possible terminal answers by rejection (raw labels never enter model).
Evaluate fresh train-scale expressions, deeper full trees (depth4–6) and
skewed expressions with substantially longer nesting (depth8–12). Also
evaluate XOR-only stress to distinguish easy AND/OR short circuiting from
true long composition. Primary six-tick native accuracy and identical
unperturbed 12/18-tick longer-depth evaluation. Exact success probabilities
and sampled successes, all independently checked. Long expressions outside
six-tick receptive field are diagnostic only.

Common ordinary prefix, six ticks per proposal. Every post-prefix update
generates all four noisy prefix donors (three ticks), then four suffix
computations (three ticks); ordinary fixed generates the same donors
deterministically. Modes: fixed, independent hidden noise, same-observation
reuse (uniform donor from same expression, selected with replacement),
same-switch (reuse until 75%, then fixed). Every donor gradient flows
through actual prefix, including reused ones; unused donors still charged.
Matched episode counts, active/padded recurrent work, initialization,
task and action random streams, and prefix hash. Snapshot donor choices
carry no reward information. Noise-free from-zero evaluation in all arms.
The mechanism changes correlation/reuse, not marginal latent support.

Default target 1200 updates, first 300 common ordinary, switch after 900.
Four paired seeds (42–45), batch 32 trees, 4 rollouts, width 16.
Pre-treatment baseline smoke may adjust training distribution or prefix
if needed to establish meaningful competence; record any such changes
before treatment evaluation. Decision: whether same-reuse exceeds
independent-noise and fixed on held-out nesting at matched inference
compute, whether any benefit survives ordinary continuation, and whether
this merits a richer symbolic-domain experiment. No claim of general
mathematical competence, novelty, or exact reproduction of corridor policy.

### Ordinary-only qualification

No treatment has been run during implementation. Ordinary-only 600-update
qualification yielded native exact probabilities 84.28/84.30/68.53/84.29%
(seeds 42–45; 64 fixed evaluation boards). Deeper12 71.84/71.84/65.59/73.38%;
skew18 74.95/76.51/60.91/74.94%. This has clear non-ceiling competence and
headroom; preserve registered 300-update common prefix and 1200-update
budget. Add XOR-only short expression diagnostic, before treatment, to
distinguish lack of any learned XOR rule from failure to extrapolate it.
The generator balances answers, but short expressions can repeat across
splits because their support is finite; deeper and skewed structures are
disjoint by depth/shape. Exact gradient tests verify full donor gradients.

## Completed panel and frozen replay

Fixed/independent/same/same-switch mean exact success (%):

| split / ticks | fixed | independent | same | same-switch |
|---|---:|---:|---:|---:|
| native 6 | 82.81 | 82.53 | 82.44 | 82.77 |
| deeper 12 | 69.30 | 67.30 | 67.93 | 69.12 |
| depth-six 18 | 61.94 | 59.28 | 58.56 | 61.32 |
| skewed 18 | 79.08 | 75.76 | 79.87 | 79.86 |
| short XOR 6 | 55.85 | 55.86 | 55.85 | 55.85 |
| skewed XOR 18 | 50.59 | 49.80 | 50.00 | 50.00 |

Same reuse's tiny skewed gain relative to fixed (+0.78 points mean) is
consistent across seeds (+0.78,+0.78,+0.007,+1.56 points), but the other
splits provide negative evidence against broadly superior computation.
No exceptional policy discovered. All 480 saved-weight replay panels
match sampled counts, probability roundoff ≤2.99e−8.

Post-hoc independent bank of 1,024 short mixed expressions and exhaustive
depth-one XOR truth-table evaluation clarify the limitation. Every arm
in seeds42,43,45 computes OR instead of XOR, while seed44 in every arm
computes constant zero for depth-one XOR. Root XOR success in the fresh
mixed bank is 63.13% for each arm (AND ~88–89%, OR ~93–94%). Thus the
required primitive XOR procedure remains unlearned, and long mixed skew
performance can be explained by partial composition/short circuiting.
This is a useful negative test, not an impossibility result for symbolic
learning. Exact replay and diagnostic: replay.py, replay.json.
