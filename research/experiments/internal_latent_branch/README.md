# Internal computational workspaces: paired graph-puzzle pilot

## Preregistered hypothesis and decision (before any smoke or training)

A learner independently allocating a fixed budget across distinct latent
computations may develop useful decision procedures unavailable to, or less
reliably learned by, a single serial recurrent stream. The test is an
expressive but small graph puzzle, not a reproduction of DeepMind Sokoban.
The graph and reward are unchanged across arms. No solution hints, path
labels, intermediate rewards, or named planning roles are supplied.

Task: two candidate starts in a directed graph each lead along a chain
to a distinct terminal. The agent sees all edges, separate candidate-start markers and
the goal/dud markers and must select the start that reaches the goal. A scalar
walk through the graph independently verifies the sole terminal reward.
Node labels are uniformly permuted; unrelated distractor self-loops fill
remaining nodes. Training chain lengths are independently sampled from
1..3; final independent tests include 1..3, 4..5, 6..7 edges per branch.
All tasks have exactly one correct choice. This is a consciously minimal
planning task; the graph adjacency and shared graph-local recurrent
updates are structural priors, not learned algorithms, and this test doesn't
establish general-purpose mathematical creativity.

The shared recurrent operator receives the currently selected workspace,
static node features, and neighbor states along incoming and outgoing
edges. It updates every node once per internal tick. Two workspaces exist
in every arm; all start at zero. One update per tick, four ticks by default.
At a tick the eligible choices are continue workspace 0, continue 1,
fork 0 into 1, fork 1 into 0. Final readout sums workspaces and pools over all nodes before
sampling one of the two start nodes. No role is assigned to any
workspace. The router sees both workspace means and uses terminal reward
only. Compare:

- serial: always update workspace 0 (workspace 1 remains zero);
- random: uniformly sample routing decisions, no routing policy gradient;
- learned: sample decisions from a learned router; REINFORCE with the
  same terminal reward as the final action;
- learned-switch: learned routing first, then serial routing (switch at
  60% of updates); probes whether training transfers to single-workspace
  execution rather than solely providing a better inference interface.

All arms share initialization, task and output-sampling random streams,
task distribution, recurrent/readout parameter counts, optimizer,
episode counts and primitive recurrent updates. Router is evaluated in
all arms but not trained in forced/random routing. Final evaluation
includes each arm's native policy and a forced-serial policy with the
same four internal ticks, plus independent 8-tick diagnostic. Fixed
parameter count does not imply identical effective state memory; expanded
workspaces are an architectural degree of freedom, not a pure data
intervention.

Primary comparison: held-out 4–5-edge chains at four ticks (same primitive compute),
plus retained serial performance. The 6–7-edge panel at four ticks is diagnostic only: the graph-local receptive field makes both-length-seven cases unidentifiable. The eight-tick panel is an equal-budget stretch diagnostic without this structural limitation. Secondary: route usage, fork frequency,
state diversity (RMS difference), test-time computation sweep. If ordinary
already reaches ceiling, or all arms fail to learn meaningfully, do not
interpret small differences as evidence for novel computation. A serial-inference
gain suggests learned transfer; native-only gain might be an ongoing
interface advantage. No claim of mechanism without more direct analysis.
Use four paired seeds for a discriminating pilot; not a significance-only
replication. All output records include task checksums, seed, resolved config,
actual ticks, episode counts, terminal successes, independent evaluation
and elapsed wall time.

### Smoke-driven design correction (before substantive comparative run)

The initial 20-update smoke used identical start markers and a readout
at the candidate start nodes. That design makes held-out paths longer
than the message-passing radius provably invisible to either branch or
serial at the original tick count. It therefore tests a structural
constraint rather than the intended question. Before substantive
training, replace the identical start markers with distinct candidate
markers and use a permutation-invariant global readout over all nodes.
This permits bidirectional local information to meet in the middle,
allowing an expressive model to solve some longer chains at fixed ticks.
All arms use this corrected architecture. Smoke results are not scientific
results and are excluded from the registered panel. At four ticks the
local radius is three, so chains with both lengths seven still exceed
the maximum overlap radius; those cases are an architectural diagnostic,
not evidence of lack of skill. The eight-tick evaluation removes this
limitation.

### Smoke outcome and reproducibility

After the readout correction, all five unit tests passed (native vs scalar
verification, finite-difference policy-gradient check on every parameter
tensor, equivariance to node relabeling, deterministic traces, schedule).
A 200-update smoke, seed 42, 512 per split: ordinary sampled success
479/512 in-domain, 431/512 held-out 4–5 edges, and 265/512 at 6–7 edges.
Learned routing remained near chance; forced-serial evaluation of that
model also near chance. This is a smoke rather than a result; it tests
that the ordinary model can actually learn and that fixed-tick
generalization exhibits meaningful headroom. The prespecified 1,600-update
panel is to distinguish delayed competence vs lasting routing failure.

From this directory, using Python and NumPy:
```sh
OPENBLAS_NUM_THREADS=1 python3 -m unittest -v test_run.py
OPENBLAS_NUM_THREADS=1 python3 run.py --mode serial --seed 42 --updates 200 --eval-n 512 --output /tmp/latent-smoke.json
```

The scheduler script runs 16 independent runs (four modes × four paired
seeds) with 1,600 training updates, groups=24 tasks and eight rollouts per
group (307,200 episodes × 4 recurrent updates per run), hidden width=16,
Adam lr=0.004 and 2,048 evaluation tasks per split. Python/NumPy only;
stage run.py, test_run.py, audit.py, README.md and sweep.sbatch. No
submission by this authorship session. If merged into a larger shared
node sweep, run individual mode/seed commands as appropriate and audit.

The two-workspace operator cannot make the graph receptive field grow
faster than the same number of serial updates. A negative result may reflect
the need for serial depth on this task; branching is intended to preserve
competing computations, not magically increase message propagation speed.

### Pre-panel critique correction: actual alternative computation

With a deterministic shared recurrence and zero scratch initialization,
every workspace is merely F^k(0) for some depth k; branching doesn't create
a genuinely different computation of the same depth. Therefore, before
the substantive panel, introduce independent isotropic Gaussian noise
(std 0.05) into each recurrent preactivation during every tick, shared
as a matched random stream across all four training arms. Two one-tick
computations can now genuinely differ; copying and preserving scratch states
can preserve alternatives. The serial control gets the identical noise
and tick count, not a cleaner version of the task. The noise is not a
reward or a task-state perturbation. Final evaluation uses both the
original noise-free recurrence (primary retained skill test) and the same
noise distribution (secondary computation-interface test). Noise-free
branch execution could still merely combine different depths, so a gain
there alone would not establish that the router acquired alternative-plan
reasoning. Router choices depend on both workspace means, not hidden labels.

At the 60% checkpoint, all arms are evaluated immediately before the
learned-switch arm drops branching, with the same held-out diagnostic
panels as final evaluation. The learned and learned-switch parameter
hashes and task/noise streams must agree at this point. Evaluation is
independent of training and no held-out result selects a checkpoint.
Original deterministic smoke outcomes are retained only for implementation
history, not included in panel. The corrected noisy pilot is hypothesis:
model-directed routing learns from genuinely differentiated computational
states better than serial or random routing at matched stochastic compute;
if it learns only to avoid branching or shows no valid transfer, the
hypothesis receives no support from this task.

Revised shared-noise smoke: all six tests passed including deterministic
versus differentiated equal-depth workspace test and gradient check with
fixed noise. In the corrected seed-42 200-update smoke (256 evaluation
graphs per split), serial noise-free achieved 242/256 in-domain and
214/256 held-out 4–5; same-noise eval 234/256 and 197/256. Learned router
was near chance on that short smoke. Learned and learned-switch checkpoints
at update 120, including native/serial/noisy evaluation and optimizer,
task and noise hashes, matched exactly. This establishes execution and
control integrity, not a comparative result.
