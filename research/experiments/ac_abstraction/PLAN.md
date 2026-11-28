# Registered discovery hypothesis: context-conditioned program composition

This is an original small finite AC experiment, not a reproduction of PPO in
ACSolverX. The objective is standard elementary AC trivialization;
see ../../ANDREWS_CURTIS_EXPERIMENT_PITCHES_2026-11-27.md.
Hypothesis: if coordinated elementary actions matter, a policy that can
compose an action program before executing it should acquire more useful
behavior than ordinary stepwise RL, independent of static chunks. Does it
retain the gain when all chunk actions are unavailable?

Native ordered pair of freely reduced words on two generators, signed letters.
Legal moves: right multiply one relator by the other or its inverse, conjugate
one relator by one signed generator (12 actions, matching barrier pilot). Every move reversible.
Goal is a pair of distinct signed generators. Length cap 10, exceeding cap
consumes proposed primitive slot and leaves state unchanged. Independent
scratch-list replay checks every accepted training/evaluation episode;
no solved labels other than original goal. BFS from goals certifies all data
solvable under cap; only raw state is observed. Distance used solely to form
fixed train/evaluation strata, never as policy feature or reward. Fixed
stratified source distribution across all arms. Group holdout via all generator
signed relabeling, relator inversion and swap, deterministic hash; training
uses distances 2–6; heldout evaluates depth 2–6 and 7–9 (depth extrapolation).
Avoid claiming abstract equivalence-class separation (all states trivial).
Test roots are distinct training roots but heldout states may naturally be
visited as intermediates; report actual visitation and never-visited root
performance separately. Maximum primitive horizon 16. A context may be simpler than published
AC datasets; results only on this finite graph.

Four arms: (a) primitive-only, (b) primitive + random fixed chunks,
(c) primitive + successful-trajectory frequency-mined chunks, (d) primitive +
model-authored contextual programs. All start from identical ordinary
policy/Adam/RNG at update 400; common phase uses ordinary primitive decoder,
and only training trajectories contribute frequency chunks. Thereafter all
arms receive same root draws and number of optimizer/rollout slots. Each arm
reserves half of training episodes primitive-only; all chunk arms share
the same primitive decoder throughout. Programs have generic lengths 2,3,4
(4 slots each); policy selects program identity and, endogenous arm only,
emits all primitive tokens before executing from its original observed state
via shared primitive logits and learned option/position/previous token
parameters, all trained using terminal policy gradients. No mathematical
macro library or mode selection reward. Random/frequency programs have
same slot lengths; option control is a categorical selector. Primitive slots
and actual primitive actions counted; all episodes stop on first success.
Budget up to 1,800 updates ×128 episodes ×16 primitive slots; four paired
seeds 42–45. Reserve fixed evaluations every 200 updates, primitive-only and
library-on for every arm (both identical for primitive). Same root and
sampling seeds. Report per-depth solves, independently replayed counts,
actual attempted and padded primitive steps, gradient updates, selected
programs, observed option identity/sequence effects. Frequency arm may
have increased nominal parameters vs unused control rows; report precise
architecture. No claim that program token sequence is semantic abstraction.

Primary comparison: heldout depth 7–9 and 2–6 under library-off. Secondary:
library-on success, resource-adjusted active primitive costs, coherent program
effects over distinct contexts. Hypothesis fails if endogenous gain appears
only with library or is matched by random/frequency chunks. If ordinary
policy is near ceiling on all depths or all arms are all-zero, treat as a
floor/ceiling diagnostic, not evidence for/against creativity. No more
compute purely for replication. All code and source hashes/run records retained.
