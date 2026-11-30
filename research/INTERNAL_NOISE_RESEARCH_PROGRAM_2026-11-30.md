# Internal noise and learned computation: follow-up research program

User: "Oh my god some of these results are incredible. Suggest how we may do followup experiments for #1. I want to throw everything we have at it, from every angle, small and large investigations. Use as many subagents as you'd like."

Three independent agents reviewed the existing experiment and proposed
mechanistic, training, and cross-domain investigations. This is a proposal
only; no new training or scheduler allocation in this discussion.

## Evidence and central question

[First panel](experiments/internal_computation_panel/README.md) and
[followup](experiments/internal_computation_followup/README.md).
Four seeds, ordinary first 100 updates, six recurrent ticks per decision,
terminal-only reward, shared transitions and compute, post-tanh additive
Gaussian hidden noise sigma .1 during training, absent at evaluation.
Longer corridors at 18 clean ticks 61.7% ordinary vs 92.5% noise, more
junctions 42.9% vs 73.1%, very long 36.1% vs 59.6%. Native six-tick
performance does not improve. Other internal noise/reuse outlier and
retention findings are relevant but distinct. Toy graph locality
imposes hard reachability limits at short compute. No general claim
about full Sokoban or LLM reasoning.

Question: does perturbing internal computation during RL favor learned
procedures that extrapolate beyond the computation used in training?
Possibilities include stable attractors, robust information transport,
larger decision margins, less clock-specific computation, altered
exploration, and stochastic optimization path selection. Not mutually
exclusive; do not prescribe preferred algorithms as reward.

## A. Frozen mechanistic audit (cheap; first)

1. Full state-space diagnostic: all existing policies, independent
   held-out geometry, ticks 1..128/256, success vs shortest signal
   distance, number of junctions, topology, node count separately.
   Measure native readout, first durable correct readout, stable-tail
   area after reachable depth, oscillation amplitude and greedy versus
   probabilistic success. Never oracle-select the best tick.
2. Goal vs nuisance propagation: paired goal swaps between fresh
   zero-state runs; separately inject small isotropic transient hidden
   disturbances. Measure spatial/temporal norm of goal-dependent signal,
   nuisance impulse response, and their ratio, not only raw magnitude.
   Identify arrival speed, attenuation/growth, whether correct margin
   emerges and remains. Geometry controls: fixed distance with varying
   distractor lengths/degree, isomorphic relabeling.
3. Analyze recurrent dynamical systems: local Jacobian-vector products,
   finite-time amplification, directional gain, fixed-point residual,
   oscillation periods. On homogeneous degree-two corridor linearize
   about actual fixed point if one exists using self/neighbor weight
   matrices and tanh derivative. Compare spatial Fourier modes and
   nonlinear trajectories; local stability is not global proof.
4. Readout versus computation: independent probes on disjoint boards
   test if useful goal information reaches root despite wrong action.
   Frozen readout-window averaging and calibrated greedy readouts are
   diagnostic only, charge inference compute. Causal gain sweeps,
   norm-matched random ablations and matched-coordinate patches can
   falsify proposed mechanism; do not label intervention-aided score
   independent capability.
5. Persistence vs revisability: fresh, same-goal continuation, changed
   goal continuation at matched total ticks; diagnostic perturbation
   recovery; nonmonotone phase analysis. Avoid confusing a lucky phase
   with robust recovery (already observed in replan followup).

## B. Training intervention identification (small CPU panels)

6. Noise localization: clean, all six ticks, first five only, final
   only, isolated random tick, calibrated action-logit noise. Match
   total noise energy where relevant, calibrate induced action KL /
   margin variance at frozen common checkpoint (approximate and
   report residual). Final-only tests readout/exploration rather than
   perturbing recurrent stages. Include input-noise and update-noise
   controls only as separate hypotheses. Keep identical native test
   depth; all perturbations removed.
7. Noise geometry/dose: sigma .025/.05/.1/.2 (including zero and
   original), bounded uniform vs Gaussian matched RMS, pre-/post-tanh
   and clipped post-tanh (original can exceed deterministic [-1,1]),
   temporal iid vs shared across ticks, spatial iid vs shared across
   nodes. Distinguish recurrent trajectory variation from generic
   regularization. Stage sequentially; do not run huge full factorial
   before locating effect. Also compare parameter/gradient perturbation
   separately, note each changes different quantity.
8. Correlation test: same marginal per-tick noise, independent across
   four same-task rollouts vs shared within group vs paired shared
   vs antithetic. Independent action RNG. Group-relative advantage
   covariance can change, so log gradient covariance, mixed-return
   groups, proposal counts and use estimator-matched control. Motivated
   by snapshot exceptional result; asks whether stochastic learning
   dynamics rather than wider support select rare procedures.
9. Noise x variable-depth factorial; variable depth alone supports
   extrapolation with tradeoff. Also randomized internal update schedule:
   every node gets same expected updates, asynchronous order vs fixed
   schedule; charge actual update and matmul costs. Structural dilation
   separate training distribution control; not a pure noise comparison.
10. Scale and efficiency: training depth 3/6/12 with appropriately
    reachable training instances, independent test depth 1..96+ and
    size/distance. Fixed larger training depth compute-matched comparison
    changes number of episodes if budget fixed; report both. Evaluate
    all pre-specified checkpoints, not selected maximum.

## C. Acquisition and destruction

11. Save full weights, Adam moments, all RNG streams every 10–25
    updates around transition; prospectively record frozen test curves
    on diagnostic bank and final untouched confirmatory bank. Track
    when extrapolation emerges relative to native success, and how
    perturbation/noise affects the actual training return and gradient.
12. Fork exact same noise-trained checkpoint with optimizer intact:
    continued noise, zero noise, gradual fade, small constant floor,
    remove then reintroduce. Fresh-Adam control reproduces limitation
    in existing followup. Evaluate at same training updates/active ticks,
    count nonzero gradient and momentum-only updates separately.
    Does capability disappear before native performance changes?
    Do saved moments or particular parameter groups explain fragility?
    No test-bank-based checkpoint selection in primary effect.
13. If trajectories suggest a stable local propagation operator,
    compare model-free noise against analytically motivated regularizers
    (Jacobian/spectral) as separate attribution controls, not our
    terminal-only mechanism. No process reward or probe signal in main
    experiments.

## D. Cross-environment and architecture program

14. Real Boxoban DRC: use released baseline/training pipeline, fork
    weights and exact optimizer if available; native shaped reward stays
    fixed within reproduction. Add hidden noise only to repeated
    deliberation. Compare ordinary and calibrated logit noise; evaluate
    unassisted native and extended depth, new geometry/box counts,
    multi-box conflicts. Separately test terminal-only reward variant
    with its own baseline; do not confound reward change and noise.
    [Learned planner](https://github.com/AlignmentResearch/learned-planner),
    [mechanistic study](https://openreview.net/pdf?id=z025sIH4Nq).
15. Exact arithmetic: bit-local recurrent addition/subtraction, whole
    output equality reward, small train widths and larger unseen
    width/carry/borrow chains. All evaluations universal or exact
    per instance; monitor sparse success at training, no partial-bit
    reward. Basic algorithmic propagation positive control, not enough
    to claim creativity.
16. Weighted routing and graph reasoning: cycles, multiple valid paths,
    competing goals, cost-constrained path choices; heldout branch
    coordination, geometry and diameter independently. Native terminal
    legality/cost verifier, no path labels. Include shortest path or
    known cost only as evaluator; distinguish more external decisions
    from longer internal computation.
17. Constraint satisfaction: graph 2-colouring as propagation control,
    3-colouring, tiny Latin squares and Sudoku for conflict resolution,
    bipartite matching with long alternating paths. Exact feasibility,
    no supplied witness; characterize task generator shortcuts and
    reward starvation first. Goal is multiple interacting constraints,
    not only amplification of a travelling wave.
18. Symbolic/math and circuit variants when ordinary competence and
    headroom established: benign reversible synthesis and AC group
    rewriting, exact endpoints, parameterized width/composition tasks.
    Do not force existing experiments into recurrent architecture.
19. Architectural transfer: local tanh recurrence vs shared GRU/
    ConvLSTM, tied residual block, small tied-attention recurrent solver
    on exact mathematical tasks. Compare noise/noise-free *within*
    each architecture, match primitive operation budget and task split.
    Global attention removes local signal-transport bottleneck; useful
    discriminator. Larger experiments on recursive reasoning models
    only after smaller transfer evidence. Native non-recurrent token
    reasoning is not the same intervention; no general LLM conclusion.

## Literature context and overlap

- [Noisy Recurrent Neural Networks (2021)](https://arxiv.org/abs/2102.04877):
  analyzes implicit regularization, stability and larger margins.
- [Logical Extrapolation Without Overthinking (2022)](https://arxiv.org/abs/2202.05826):
  studies recurrent deterioration, recall and progressive training;
  essential comparator.
- [Neural GPUs Learn Algorithms (2015)](https://arxiv.org/abs/1511.08228):
  short-to-long algorithm learning with dropout/gradient noise and
  parameter-sharing relaxation.
- [Reasoning with Neural Cellular Automata (Sept 2026)](https://arxiv.org/abs/2609.36126):
  very close overlap: local recurrence, asynchronous updates, noise,
  replay, damage/goal swaps, OOD scaling. Uses supervised target
  embeddings (maze/Sudoku terms), not just terminal verifier. Their
  inference noise also helps in some regimes. Important baseline for
  separating method-specific novelty from known mechanism.
  [Methods](https://arxiv.org/html/2609.36126v1).
- [Depth-recurrent language model (2025)](https://arxiv.org/abs/2502.05171):
  shows recurrent latent depth is a real model family, not evidence
  that our intervention improves it.

No claim of novelty for injecting noise or iterative generalization.
Potential contribution: terminal-reward RL alone selects different
computational procedures, with prospective evidence of acquisition,
loss, causal explanation and transfer. Existing literature may already
cover some candidate designs; inspect before strong claims.

## Execution order

Parallelize A frozen diagnostics and B localization/correlation pilots
on Trillium CPU; C exact-state checkpoints integrated into those
training runs. In parallel qualify richer graph/arithmetic/CSP and
real Boxoban baseline (do not launch full-size training before a
discriminating question and resource estimate). Then run cross-domain
noise ablations; advance to larger recurrent architectures if the
mechanism transfers. Each run needs a recorded hypothesis, falsifier
and decision it informs, matched terminal objective, independent
evaluation and transparent compute accounting. Avoid mere replication
for significance; do not withhold informative negative/fragility
findings. No experiments registered for launch yet.
