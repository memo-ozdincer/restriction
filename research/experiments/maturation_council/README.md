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

## Integrated findings

### The distinction is real, but not semantic novelty

The independent [structural audit](../revival_pattern_audit/README.md)
reproduced all 16 seed/arm frozen replay counts exactly, then saved
actual verified successful suffixes and removed literal state cycles
across each complete joined path. Of the 162 adaptive-full repaired
points, 150 historical prefixes contain cycles (median raw21.5 vs
cycle-erased3); 31 repaired paths return to the original root after
capture. Thus neither historical prefix improbability nor repair
success alone means a useful old mathematical method survived.

| Late policy | Repaired initially all-fail points | Retain >=3 old edges | Strict retained old edges less likely + new suffix more likely |
|---|---:|---:|---:|
| Ordinary |73|33|18|
| Uniform full |117|42|21|
| Adaptive full |162|60|40|

The [exact counterfactual audit](../revival_counterfactual/README.md)
measures continuation success at the identical old state/residual
horizon, and root arrival at that state, accounting for earlier
alternate routes. Among 162 adaptive repairs, 134 have exact
completion probability >=10% and >=10x the common probability.
Of those, 95 have archived-time state occupancy <0.001 and >=10x lower,
but only 27 remain below0.001 at every earlier single time and 19
have union bound <0.001 across all earlier/equal arrivals. Exact
historical prefix probability grossly overstates necessary forgetting:
a better current route can reach the same state faster.

Intersect strict structural40 with exact matured-continuation24:
six examples also satisfy the rare-endpoint union bound <0.001,
and retain >=3 genuinely surviving old edges; three preserve the
whole cycle-erased old prefix. These are descriptive selected
examples, not a semantically certified new mathematical principle;
some already have high root success by other routes. The historical
state itself can be undone by the new continuation.

### Concrete examples

- Seed44,index43: root (XXyxy,xyXYY), old25-step prefix erases to7,
  six survive in repaired route, final old step undone. At the
  archived state (yXXyx,YYYx), exact common completion5.48e-6,
  ordinary final4.60e-9, adaptive final84.47%. Root common9.88e-7,
  ordinary4.03e-6, adaptive98.77%. Arrival upper3.25e-5 by archived
  depth under adaptive. Old retained edge NLL1.324→1.475; new
  actual suffix NLL0.786→0.034. Native root attempts ordinary0/128,
  adaptive127/128. Exact joined route absent from latter finite
  sample, but all surviving new suffix edges appear. Structural
  complementarity and capability access, not causal proof this
  particular diagnostic trajectory was used in training.
- Seed42,index8: old41 steps→5, final continuation undoes last2,
  retains first3; full19-edge repaired route appears naturally in
  adaptive root successes although exact old endpoint is very rare.
  Illustrates why preserving useful structure differs from preserving
  the entire historical path.
- Seed42,index131: old51 steps→10, all retained, three new moves,
  mature continuation95.47% and rare endpoint, but ordinary root
 99.96% (shortest path3 vs repaired13). This is a valid alternative
  route, not evidence of benefit. Seed42,index158: old26-step loop
  returns to root, erases completely; ordinary/adaptive already
  generate the same six-move solution. Forgetting the loop is good.
- CNOT H12 actual training chronology, stricter first-success after
  earlier zero-hit: uniform full36 keys,33 retain>=3 old edges,
  mean4.33 retained vs3.02 among4780 first-positive keys without
  earlier observed zero. Longer/harder inputs confound comparison;
  capture weights not retained. Do not infer utility from counts:
  drift40 matured keys but lower root score.

Structural audit is a post-hoc frozen re-generation of common
failures, not evidence of the precise historical training lineage.
All old/suffix paths verified, matched fixed old-vs-later state/horizon.
Finite fresh root route sample absence is not proof of non-discovery.

### Direct causal timing contrast

One new timing job 2980953 (def-zhijing debug, 76s, exit0), 4 seeds,
fixed unfiltered bank of 582 source failures, matched 900 continuation
updates split 300/300/300, identical block-local root schedule and
random streams. Early=revival/ordinary/ordinary;
late=ordinary/revival/ordinary. Both have same final ordinary block;
early has another ordinary block before it, so post-revival age differs,
and also compare equal 300-update age. Strict Trillium common weights
reproduced; Mac integration smoke discrepancy D-173. All reward from
actual complete native rollouts. See counterfactual report and timing
artifacts for budgets and exact audits.

| Schedule | Exact final representative barrier success |
|---|---:|
| Ordinary control (new matched schedule) |2.36%|
| Early suffix |2.38%|
| Delayed suffix |6.47%|
| Early full prefix |7.83%|
| Delayed full prefix |3.73%|

At equal 300-update post-revival age, suffix early4.64% vs late6.47%;
full early6.00% vs late3.73%. Delayed replay yields more fresh
successes, yet full prefix delayed learning is not universally better.
Maturation is a phenomenon; a fixed delay is not a proven algorithm.
Training order and credit interact with specialization.

## Implication and research focus

The conservative conclusion: preserve *opportunity* to revisit old
experience, not beliefs that old reasoning was good. A mature policy
may learn downstream capability while suppressing historical route
access. In a subset of cases, real old edges and newly likely
continuations form a verified solution. In many other cases the old
path is redundant or obsolete; unconditional restoration may damage
currently useful patterns. Exact state equivalence can identify
literal loops for these environments, but do not apply naive text
loop deletion to Lean or reasoning traces.

Important distinction between full-prefix credit and ordinary RL:
once a fresh continuation verifies full success, the historic prefix
can receive explicit positive off-policy credit; original terminal
objective is preserved, not unbiased gradient estimator. No human
proposed correction, intermediate reward or mathematical ranking.
Evidence is about temporal complementarity and lost access, not
novel mathematical principles or universal superiority of archive
methods. Strong next test is generic selective credit of surviving
exact state transitions versus raw prefix and suffix-only, plus
fresh mature-policy failures at matched depth versus old failures.
Timing experiments show just waiting is not enough; separate
discovery/access from execution and retention. No further runs launched.
