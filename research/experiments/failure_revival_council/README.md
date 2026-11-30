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
