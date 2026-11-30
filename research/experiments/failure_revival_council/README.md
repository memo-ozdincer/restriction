# Failed-trajectory revival council

User steering (verbatim):
> I actually really want to investigate 3. I seriously find the failed trajectory --> keep --> revive it smartly (not like a hindsight way like that one repair paper did), but rather just keep it in the bank, and allow for there to be repairs through actual rollouts.
>
> See how we can consistently do this (choose good failure points, etc.) accross different environments and different tasks, and if the subagents have any other cool ideas related to this finding, do it. I think this is the most promising direction, and it seems extremely interesting. ssh trillium-cpu is available. Start the subagents, begin by asking them to critique, then propose and experiment, manage them, try to share information between them, etc. Start the subagents

Registered 2026-11-30 before experiments. Prior motivating finding:
[AC gateway council](../ac_gateway_council/README.md), norm-matched
retrospective credit for historically failed prefixes after freshly
verified successful continuation broadened access; ordinary specialization
recovered downstream execution. This is not supervision on supplied
repairs, relabeling the goal, or reward for a partial trajectory.

## Core criteria and council critique

- Keep failed native trajectories and prefix provenance; a candidate
  remains a failure until a new actual rollout completes the original
  goal. Independently replay the full joined trajectory.
- Failure-point selection must rely on model experience, not oracle
  distance, mathematical relevance, known continuation, solvability
  filtering, human-designed milestone or changed terminal reward.
- Original residual horizon is respected. No free steps or free
  successful prefix tokens; count source generation, fresh proposals,
  reset cost, extra replay gradients and padded/active budgets.
- Deduplicate or identify repeated (root,state,depth) candidates; report
  age and repeated use. A new rollout may give the same state evidence
  even if the previous policy had failed there.
- A high estimated suffix success rate can farm easy practice, and
  low success rate may waste exploration. Test uncertainty/mixed-group
  selection based on fresh terminal outcomes vs uniform depth-matched
  selection, with explicit unseen-point exploration; nonstationarity
  and stale outcomes are possible. No labels provided by a solver.
- Full-prefix credit from verified repaired trajectories is off-policy
  self-imitation; not ordinary on-policy gradient. Norm-match where
  possible and compare suffix-only, otherwise extra gradient compute
  can confound attribution.
- Evaluate independently from original roots, without archive or
  assistance, held-out tasks where feasible. Track actual repairs and
  re-used prefixes, access and conditional completion, training and
  test competence, late ordinary specialization. Do not claim
  generalizable skill from successful continuation alone.

Three agents independently critique and implement: AC, Sokoban/sliding
puzzles, CNOT. Common selector uses fresh grouped terminal outcomes
and a generic measure of reward variation with exploration. A distinct
candidate is revisit selection by policy drift since capture, no task
heuristics. Each agent registers exact protocol; full task/compute
comparisons are separate, not pooled as identical samples.

Live Trillium login tri-login02, def-zhijing association valid and no
active jobs at initial check. Other sessions have related snapshot and
peer research; no unrelated files touched. Unique job directories.

## Related research (primary sources checked during council)

- [Go-Explore](https://arxiv.org/abs/2004.12919) establishes remembering
  states, returning, then exploring, including later robustification.
  Prioritized state archives are not novel in themselves.
- [Prioritized Level Replay](https://proceedings.mlr.press/v139/jiang21b.html)
  prioritizes training contexts by learning potential and staleness;
  generic learning-potential scheduling is established.
- [Credit Assignment with Resets](https://arxiv.org/html/2605.25507)
  RRPO/SRPO chooses random or model-localized failed trace prefixes,
  generates fresh suffix groups, and masks all prefix credit. Our
  persistent failure-bank experiment explicitly compares against this
  kind of suffix-only policy update; no model-authored error diagnosis.
- [Rollout Pass-Rate Control](https://arxiv.org/html/2605.05112v3)
  targets balanced binary outcomes via replay, uses successful prefixes
  for hard skewed groups and failed prefixes as handicaps for easy
  skewed groups, adapts depth, and masks replayed prefix from gradient.
  Optimizing p(1-p) or mixed success is not a novelty claim. Distinct
  question: when a historical failed prefix is *actually completed*
  under the same goal, should it receive retrospective verified-success
  credit, and do unused old failures become valuable as policy changes?
- [Reverse Curriculum Generation](https://arxiv.org/abs/1707.05300)
  adapts native start distribution around terminal success; different
  source from retaining failed trajectories without known solutions.

Do not claim that failure reset, adaptive selection, or replay alone is
new. Compare selective revival and full-prefix credit in a controlled
factorial where possible. User's aim is scientific discovery, not
priority claims.

## Completed cross-domain results and synthesis

All five Trillium jobs completed exit0: AC 2978528 (80s), CNOT H24
2978530 (30s), tighter CNOT H12 2978548 (29s), puzzles 2978531
(15s), repaired-key retirement 2978559 (23s). AC fixed-bank
frozen diagnostic ran locally. Total 128 trained continuation
records (AC20, CNOT44, puzzles64) with four paired seeds per condition;
the source common phase is shared within each run. See individual
reports for exact compute, independent replay, source manifests
and full archived results.

| Domain | Ordinary | Uniform suffix→ordinary | Adaptive suffix→ordinary | Uniform full→ordinary | Adaptive full→ordinary |
|---|---:|---:|---:|---:|---:|
| AC, 124 nonrepresentative heldout barrier roots/seed |14.99%|17.23%|21.32%|19.19%|**25.91%**|
| CNOT H12, full heldout finite graph roots |77.43%|90.86%|90.58%|**94.61%**|93.20%|
| Sliding puzzle |25.49%|**45.21%**|39.30%|35.16%|34.34%|
| Sokoban fixed board |65.12%|**68.61%**|68.58%|68.50%|68.15%|

All values exact numerical finite-horizon root success, average over
four seeds. Domains differ in policy/graph/horizon and heldout root
distribution; no pooling or generic LLM RLVR claim. AC heldout roots
are variants within one cyclic family; puzzle evaluation is same
board/state family, not new geometry; CNOT heldout states may be
intermediates during training. CNOT H24 near ceiling so H12 was
registered for a distinct budget-sensitivity question. CNOT uses a
slightly different posterior prior/discount and drift selector;
adaptive effects are not exact algorithm replications.

### What actually survived cross-domain tests?

1. Uniform failed-state suffix revival then ordinary specialization
   improves mean native holdout performance in all four tested domains.
   All four seeds improve in each of sliding, Sokoban and CNOT H12.
   AC adaptive+full best on barriers, all four seeds improve over
   ordinary; typical control/moderate performance falls, so not universal
   dominance. Excluding the historical gateway's entire canonical
   group adaptive full26.48% vs ordinary16.12%, uniform full19.32%.
2. Crediting the historic failed prefix only after a fresh verified
   successful continuation has substantial evidence in AC/CNOT,
   but hurts sliding and is unnecessary in Sokoban. CNOT H12 uniform
   full improves all four paired seeds over uniform suffix; deepest
   d>=8 50.07% ordinary→80.00% uniform full. At intervention end
   uniform full82.06% vs uniform suffix90.25%, after ordinary
   specialization94.61% vs90.86%. This is delayed consolidation,
   not reward from supplied repairs. Positive norm-controlled prefix
   credit is off-policy self-imitation, not unbiased REINFORCE.
3. Adaptive mixed outcomes selection is not a universal method. In AC
   it helps, in sliding it concentrates on fewer repaired points and
   loses final root performance; in CNOT H12 uniform wins. Drift
   selects successful continuations more often but less diverse keys
   and lower final root score. More reward variation or repaired
   episodes is not sufficient evidence of better learning.
4. Retiring a key after its first fresh verified success increases
   distinct repairs and partially restores sliding adaptive performance
   (full34.34→37.94%, suffix39.30→40.27%) but uniform suffix45.21%
   still wins. Sokoban becomes slightly worse. Do not prescribe
   retirement or maximizing distinct counts as universal.

### Direct evidence for maturation (the main scientific finding)

AC fixed bank of 582 actually failed-root snapshots from frozen common
policies. At each point 32 fresh continuation trials; 550 initially
give zero. Evaluate these same points under an independent repeat
of common, later ordinary and alternative trained policies, with
same residual horizons and no supplied continuation:

| Frozen policy | Initially all-fail points with at least one fresh verified success |
|---|---:|
| Independent common retry |3/550|
| Final ordinary |73/550|
| Uniform full at switch |53/550|
| Uniform full final |117/550|
| Adaptive full at switch |82/550|
| Adaptive full final |**162/550**|

Adaptive full final repairs105 points ordinary final does not,
ordinary repairs16 not adaptive,57 overlap. Adaptive final beats
ordinary on this diagnostic in all four seeds. Repairs cover25 source
training roots vs17 ordinary. Both training and diagnostic prefixes
come from model failures; the fixed bank is a post-hoc frozen test
and not the actual historical training archive chronology. Initial
all-zero is finite evidence, not proof that a point was impossible.
The common repeat controls immediate resampling luck. Later policy
change clearly alters usefulness. Offline prior-prefix NLL rises
more on repaired than never-repaired states in 3/4 depth strata
under adaptive full (ordinary even stronger); hypothesis for a
generic selector based on changed probability of historical
approaches, not established causality.

Separate actual training chronology: puzzle retirement arms retain
246 run-specific (root,state,depth) keys with an earlier all-fail
fresh revival group and a later verified successful continuation;
not globally unique across seeds. CNOT H12 also shows actual
zero-to-positive keys, avg9.25/seed uniform full vs4 uniform suffix
and1.5 mixed full. These are concrete cases of retaining an apparently
unproductive computational approach until policy learning makes
it executable. A complete original goal is always verified.

### Integrated interpretation

Failure is not a stationary property of a trajectory. A historical
prefix may become useful after the policy acquires other capabilities.
A scalable method should separate (i) retain native failed experience,
(ii) periodically probe it using fresh actual terminal rollouts,
(iii) update ordinary suffix skills and optionally positively credit
verified historic approaches, and (iv) consolidate with original
root-only RL. The evidence makes retention and fresh verification
more fundamental than any particular scheduler. Mixed outcome,
policy drift, retirement are candidates; don't turn them into
mathematical supervision or assume they are universally useful.

A future discriminating question is whether prioritizing *change in
repairability* rather than local success variance identifies matured
failure points, and whether it matters that an old approach has
become unlikely under the current policy. Evaluate against uniform
at equal depth and budget; retain never-repaired points, periodic
unbiased exploration, and compare suffix vs verified prefix credit.
No more training launched in this council, and no combined
mechanism superiority claim. Test on independent task families and
larger creative domains before making general claims.

Reports: [AC revival](../revival_ac/README.md),
[CNOT revival](../revival_theory/README.md),
[puzzle revival](../revival_puzzles/README.md).
