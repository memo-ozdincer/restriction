# Failure maturation: what did the old approach contribute?

User steering: retain the magic of RL while allowing actual terminal-verified
repair of archived failures; distinguish maturation from immediate repair;
inspect what old reasoning and new continuations look like. Old prefixes
could be forgotten useful methods, redundant old computations, or even
harmful detours; no assumption that recombining them creates new mathematics.

## Registered diagnostic agenda

Three independent agents investigate structural trajectory patterns,
frozen counterfactual decomposition, and primary literature. No new training
initially. Sources: [revival council](../failure_revival_council/README.md),
[AC fixed-bank diagnostic](../revival_ac/README.md),
[CNOT](../revival_theory/README.md), [puzzles](../revival_puzzles/README.md).
Potential hypotheses to distinguish:

1. Maturation: same native state, same goal and remaining budget,
   later policy has greater conditional success than earlier policy.
   This is not by itself novelty, preservation, or capability creation;
   ordinary training can mature states too.
2. Recombination: a verified joined trajectory contains a substantive
   old approach that the later policy would not otherwise access, plus
   a newly viable continuation. Inspect loop-erased prefix, state
   occupancy and exact prefix likelihood, alternative shorter arrivals,
   actual continued paths, overlap with ordinary successes.
3. Redundancy: old prefix merely contains cycles, revisits a state
   ordinary policy easily reaches by another route, or supplies no
   unique mathematical effect. A lower raw prefix likelihood can be
   appropriate forgetting, not lost capability.
4. Credit: learning from joined verified trajectories may change
   root-only access; prior experiments show performance gains but
   do not prove that a particular earlier method was preserved.
   A direct timing comparison immediate vs delayed bank training
   remains a separate causal question.

For these finite Markov environments, same state and remaining horizon
make prior path irrelevant to the continuation distribution. Consequently
"new mathematics" cannot be inferred from mere old+new concatenation.
All solver distances/graph calculations are offline audit-only.
No oracle-selected routes, no novelty reward. Report how much evidence
supports each alternative rather than prescribing a conclusion.

## Primary prior-art investigation

The council's literature agent found several close precedents, so no
claim that delayed refreshing, archive replay or trajectory stitching
is novel:

- [LiDER](https://arxiv.org/abs/2009.13736), [full paper](https://www.cs.utexas.edu/~pstone/Papers/bib2html-links/NCAA21-Du.pdf):
  samples stored replay states and old return, generates current-policy
  continuation, retains improved-return new suffix transitions and
  uses positive-advantage self-imitation. This is very close to generic
  historical revival/maturation. It does not retroactively credit the
  original root→state prefix or isolate lost access vs improved execution.
- [Failure-Prefix Conditioning](https://arxiv.org/html/2601.20829):
  uses rare incorrect traces of saturated tasks to recover informative
  RL signals, truncates toward useful continuation difficulty and
  refreshes prefixes; focuses recovery from misleading reasoning.
  The distinctive question is not choosing hard failures, but whether
  an old approach independently becomes useful and accessible again.
- [Go-Explore](https://www.nature.com/articles/s41586-020-03157-9):
  archive return and exploration followed by robustification is
  established precedent for preservation of access.
- [PrefixRL](https://arxiv.org/abs/2601.18795): successful off-policy
  prefixes support fresh suffix exploration.
- [DiffStitch](https://proceedings.mlr.press/v235/li24bf.html) and
  [offline trajectory stitching](https://papers.nips.cc/paper_files/paper/2022/hash/0a2f65c9d2313b71005e600bd23393fe-Abstract-Conference.html):
  combining trajectory fragments is also established, but not the
  same causal question about independently acquired competence over time.
- [Prioritized Level Replay](https://proceedings.mlr.press/v139/jiang21b.html):
  learning potential/staleness for selecting historical contexts.

Promising distinctive scientific question: ordinary RL can acquire
continuation capability while decreasing access to an older useful
approach, and historically preserved experiences may permit combinations
otherwise rarely encountered. Need compare mature-policy fresh failed
prefixes at matched depth/difficulty as another control; temporal
complementarity must be demonstrated, not inferred from stitching.
No novelty certification.
