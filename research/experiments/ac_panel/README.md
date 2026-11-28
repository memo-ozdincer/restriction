# Andrews–Curtis discovery panel

Registered before training/rollout sweeps, 2026-11-28. User authorized all
four experiments, including longer-horizon variants where informative.
Background: [pitch and peer critique](../../ANDREWS_CURTIS_EXPERIMENT_PITCHES_2026-11-27.md).
The purpose is discovery, not proving a predetermined intervention works.

## Registered questions and decisions

1. Transport: can an existing trained policy solve unseen valid changes
   to a presentation it already solves, compared with trivial symmetries
   and difficulty-matched unrelated presentations? If it can, evidence
   favors acquired transferable operations; a gap motivates investigating
   representation or generalization rather than assuming lack of skill.
2. Certified barriers: do independently witnessed necessary intermediate
   length increases explain failures beyond ordinary path depth? Compare
   shaped vs terminal-only learners and coherent exploration/branching
   against matched primitive budgets; separate crossing from finishing.
3. Failed states: how often does an unsuccessful trajectory enter a state
   from which an independent solver identifies a feasible completion
   within the remaining budget? Measure against depth-matched controls,
   and test whether uniform native branching helps if evidence warrants.
4. Executable abstractions: can an endogenous composite-action learner
   discover reusable mathematical transformations without prescribed
   substitutions? Compare random/frequency and ordinary controls;
   library-on and independently generated primitive-only replay differ.
   Distinguish learned transfer from search assistance.

The exact per-track hypotheses, task constructions, controls and budgets
must be registered in each track before the corresponding run. No reward
for elegance, novelty or preselected mathematical tricks; shaped upstream
reward is retained only in designated baseline/ablation conditions.
No claims about unresolved AK3 triviality, general theorem proving or
intrinsic impossibility from finite miss counts. Original upstream AC
actions and verifier distinct from original repository's Lean experiment;
do not modify Lean baseline.

## Provenance and compute

Starting branch work/coding-state-exposure. Initial upstream ACSolverX HEAD
6a12515fe1d95178a483b76d5553266e61122417 (remote query; each actual runner
must independently pin its used revision). Three implementation agents
own ac_transport, ac_barriers and ac_abstraction; root coordinates and
reviews. Existing unrelated experiments not modified.

Trillium CPU SSH alias reachable via login shell on tri-login04,
def-zhijing association valid and debug/compute available at initial check.
Preflight script executed locally; it flags missing NVIDIA/Ray/Triton and
pinned scratch Lean runtime, expected for this Mac CPU AC project.
No claim of Lean upstream reproduction; AC-native setup and verifier
tests are required instead. Do not run bulk work on login node.

## Results already independently audited

- [Certified barrier and coherent/branch exploration study](../ac_barriers/README.md),
  Trillium 2963442: exact cap-11 graph 350,356 vertices; matched
  held-out roots have very similar uniform finite-horizon hit rates,
  with barrier roots slightly easier in each pair at H64. Ordinary
  trained policy succeeds 131/4096 barrier vs 1233/4096 controls; blind
  failed-state branching 330/4096 vs 1513/4096; capped length shaping
  41/4096 vs 1199/4096. Effect driven by one seed/root, not broad
  superiority. Exact learned-policy recurrence on root340520, seed45:
  ordinary 1.4216% entry to solvable component, 99.27% finish given
  entry; branch 91.7452% entry, 99.95% finish given entry. Both mostly
  use same gateway. Ordinary has acquired the downstream mathematics
  but rarely reaches the region. Other seeds branch worse; all
  barrier candidates one cyclic conjugacy family, so no cross-family
  generalization claim. Coherent lineage mixtures improve controls
  but not ordinary/shaped barrier roots.
- [Autonomous abstraction](../ac_abstraction/README.md), jobs
  2963438 and 2963454: 28 training records, four paired seeds.
  Held-out primitive-only 2146/4096 ordinary, 2042 random,
  2228 frequency, 2092 endogenous. Hard strata ordinary304/1536
  vs endogenous271. Optional macro gate almost never selected;
  follow-up neutral allocation 25% of eligible decisions provided
  ~783k autonomous program invocations, ~1.60M executed macro tokens.
  Endogenous programs learned local progress compared with random
  chunks but remained worse than reactive feedback; held-out
  primitive-only 1989/4096 (hard210/1536). Gate starvation alone
  insufficient explanation. No broader mathematical abstraction
  claim: mechanism is a 2–4 primitive open-loop program grammar.

These comparisons are small finite AC-native REINFORCE experiments,
not recreations of published PPO or LLM RLVR. Exact graph verification
and primitive budgets apply locally; action caps/masks and observation
architectures differ between tracks. Do not pool their counts.
- [Frozen transport and failed-state audit](../ac_transport/README.md),
  jobs 2963476, 2963481, 2963486. Exact released AC SolverX checkpoint
  (D-171 metadata-shape discrepancy, D-172 checker correction);
  607/607 stored benchmark paths validated both ways after correction.
  32 certified parents 512/512, 87 fresh automorphic images
  1273/1392 (86/87 roots any success), matched original training roots
  511/512, joint nuisance symmetry 418/512. Image-specific matched
  training controls (length and elementary witness count) 1364/1392.
  Exact/canonical released-data exclusion is not guaranteed ancestry
  exclusion; native minimal distances not shown matched.
  Factorized symmetry: rotation0 and rotation1 each 512/512, inversion1
  511/512, swap457/512, inversion0 441/512. All 192 nuisance variants
  have same canonical one-step successor set and a transported native
  witness along identical canonical states, no longer than parent.
  Thus the asymmetry is not explained by absence of equally short
  native routes. Strong positive mathematical transport with a
  representation-sensitive failure pattern, not general inability.
- Failed-state audit: 64 paired captured policy/uniform states,
  3 steps/200-node search 0/64 each, deeper search <=12 steps and
  2,000 nodes 8/64 policy vs 13/64 random verified completions.
  All 64 captured snapshots then received 16 frozen continuations
  and 16 root restarts at identical residual horizon. Branch130/1024
  vs restart227/1024 (certified subset24/128 vs33/128); 77,600
  padded slots per arm, active steps72,819 vs66,685. Independently
  verified all successful continuations; prefix generation cost extra.
  No evidence of benefit from this particular frozen continuation
  protocol, even on the certified subset. This is inference, not RL
  training. Negative bounded search does not establish no completion.

All six cluster jobs completed exit zero; no further run scheduled.
The primary discovery is the exact learned-policy gateway decomposition,
not generic superiority of any intervention. Separate observation of
representation sensitivity in a strong released policy motivates studying
native policy invariances and mathematical abstractions. These tasks are
finite controlled diagnostics, not results on the conjecture itself.
