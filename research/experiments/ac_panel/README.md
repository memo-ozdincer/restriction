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
