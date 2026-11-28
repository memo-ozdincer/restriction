# Internal computation exposure: branching corridor planning

## Registered hypothesis (before smoke)

Training the same recurrent policy under variable depth, isotropic internal noise, or random interruptions may improve its ability to propagate actionable information and abandon stale computations on longer unfamiliar puzzles. The primary falsifying contrast is unassisted held-out success at identical inference ticks: fixed ordinary training versus each intervention, at equal padded recurrent forward/backward work and expected active ticks. This is a mechanism model inspired by the learned Sokoban planner, **not a replication of Sokoban** or a demonstration of unrestricted planning/backtracking. The task is a native finite branching corridor game: choose one of two onward paths at each junction, traverse the corridor under fixed automatic dynamics, and receive 1 only upon reaching the unique goal leaf. All other leaves fail. No hints, process rewards, path labels, or forced successful action sampling.

Each board is a complete binary tree whose branch edges have independently sampled lengths and whose nodes and two candidate orders are randomly permuted. The goal is independently uniform over leaves, so topology alone cannot locate the correct branch. Ordinary starts are the root. The learner sees public adjacency, a goal marker and current location; no shortest distances or solution paths. Its shared recurrent local operator starts with zero hidden state on each decision and reads two candidate neighboring cells with a shared scalar readout. Multi-decision REINFORCE assigns terminal reward to every visited decision, using within-board groups (no baseline supervision). Each decision incurs no intermediate reward. All trajectories have the same junction depth, regardless of success; independent replay verifies each rewarded path. Neither board structure nor inference actions change across interventions. Corridor travel length is recorded, but only decision count is fixed.

Arms: fixed 6 ticks, balanced 2..10 variable ticks (paired lengths average exactly six within update), fixed 6 plus small isotropic hidden noise, fixed 6 plus matched output-logit noise, fixed 6 with random latent partial interruption, and fixed 6 with conventional elementwise dropout at matched expected masked fraction. All use identical max tick padding and parameterization; actual active tick and perturbation counts are recorded. No perturbation at final evaluation. Train depth=2, lengths=1..2; held-out same scale, longer 2..3, long 4..6, novel depth=3 at lengths=1..2, and a geometry-imbalanced long distractor split. Fixed native 6-tick evaluation primary; 3/6/9/12/18 tick sweeps separately distinguish learned algorithm extrapolation from additional inference compute. Goal-label swap after ordinary processing is a diagnostic only, retaining latent state under a changed goal to measure stale-plan revision. Compare post hoc goal-induced activation differences versus graph distance and correct-logit margins by tick; no probe labels used in training.

A ceiling-level ordinary baseline or zero learning would make intervention comparison uninformative; report that as such, not as evidence of superiority. Fixed large graph sizes can be computationally expensive; pilot is NumPy, no torch. This toy has irreversible branch commitments, so it cannot establish Sokoban-style physical backtracking. Its strength is detecting internal propagation and sensitivity to goal changes in a known local computation architecture.

## Local baseline qualification (2026-11-28)

Before running any intervention, local ordinary fixed six-tick seed 42,
400 updates, 24 boards ×4 rollouts, attained 99.87% exact same-scale and
85.12% longer native-six-tick success (128 held-out cases), yet failed
broadly at extrapolated ticks (longer 86.9% at 9, 49.8% at 12, 48.8% at 18;
long scale 41.7% at 6, 50.0% at 9, 51.1% at 12, 35.1% at 18).
Thus an already competent model exhibits a measurable inference-depth
failure. Same-scale at update 100 was 96.97% (64-board interim screen),
while gradients were already becoming sparse thereafter. This motivates
matching an **ordinary first 100 updates** across every arm and testing
post-competence interventions rather than solely cold-start exploration.
Six implementation/gradient tests passed. Local run is a qualification
only, not one of the formal paired outcomes.

Registered full panel: seeds 42–45, 600 updates ×24 boards ×4 rollouts,
all ordinary first 100. Fixed baseline remains fixed. Five interventions
continue either to update 600 or switch back to ordinary after update 400.
The common fork hash covers parameters, Adam moments, and all RNG streams.
All arms use exactly 691,200 active and 1,152,000 padded recurrent ticks
per run (equivalent backward passes counted by design). Four seed panels
are exploratory, not significance-driven. Primary outcomes: heldout
longer/deeper exact success at native six ticks, and long-scale compute
sweep / stale-goal recovery. Same-scale retention is a control. More
thinking is not automatically a more capable policy; compare at the same
budget. Evaluate longer tasks at tick depths beyond the training maximum
as a separate algorithm-extrapolation test. Since graph message passing
has a finite causal receptive field, very long roots can be unsolvable
at native ticks irrespective of learning; don't interpret these as
learning failures. Imbalanced split is a simple geometry diagnostic,
not independent evidence of creativity. Exact probability is computed by
multiplying policy probabilities along the unique correct branch path in
an **offline evaluation only**; independently sampled trajectories use
actual simulation and primitive replay.

**Explicit structural locality bound.** With zero state and a local shared
operator, a goal marker first enters its own vertex at tick one and can
influence at most t−1 edges away by tick t. The first branch readout is
one edge along a corridor, so a target D primitive edges from the root
can only directly affect its correct first-neighbor logit at tick D or
later. In the long 4–6 split D≥8 for *every* leaf; at tick six neither root
candidate sees any target marker. Because target is uniformly sampled
independent of topology, expected first-decision success is at most 1/2
in this split at six ticks; finite sampled averages can differ. A unit test
verifies exactly identical six-tick root probabilities under different goal
markers on the same long graph. The long split at native tick budget is
therefore **diagnostic only**; its 12/18-tick sweep is reachable. Primary
longer 2–3 and deeper 1–2 splits have D≤6 for every goal and are reachable
at six ticks. Same-scale independently seeded test boards may be
isomorphic to training graphs because the grammar is small; use that
split as IID retention, not proof of structural transfer. Longer split
can overlap the all-length-two training topology; most other longer and
all depth-three/long structures are distinct. Imbalanced split is a
label-dependent stress diagnostic (correct branch shorter), not primary.
