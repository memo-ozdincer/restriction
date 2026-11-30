# Terminal-outcome-guided failed-trajectory revival: Andrews–Curtis

[Registered plan](PLAN.md). A prior experiment found that retrospective
credit for an actual verified full trajectory arising from a failed-prefix
continuation, followed by ordinary specialization, can broaden access to
previously suppressed mathematical paths. This panel changes only how
failed root snapshots are selected. A 2x2 selector/credit factorial
separates fresh terminal-signal selection from prefix credit.

## Method

Keep unchanged 12 elementary actions, cap11 native graph, bank, 32-hidden
unit MLP, Adam, same group-centered terminal-return estimator, horizon64,
8 groups of32, original seeds42–45, common600 ordinary updates. Four groups
per update branch from a uniformly maintained per-root reservoir of failed
root snapshots; 600 intervention updates then 300 ordinary specialization.
Every snapshot has exact original prefix, restores only the actual native
state with residual horizon, samples new suffixes, and earns reward only
for independently replayed complete root-to-goal paths. Root-only control
continues ordinary throughout. No externally supplied continuation,
gateway, progress score, solver distance or heldout data in training.

Uniform selects random snapshot. Adaptive draws identical uniform anchor
from the current bank, then chooses within anchor's exact depth:
25% uniform exploration; otherwise maximal observed p(1-p), where
p=(1+discounted hits)/(2+discounted trials), .8 decay per100 updates.
Unvisited points score zero; random ties. Every trial outcome comes from
fresh suffix rollouts, no extra probe budget. Thus tested pure groups
receive a small positive smoothed score and may outrank unexplored points;
fixed 25% exploration avoids excluding unseen points entirely but this is
not an optimal bandit guarantee. Full credit adds positive verified
historical-prefix imitation only for successful sampled suffixes with
positive centered advantage, norm-matched to original suffix gradient.
The added prefix gradient is off-policy self-imitation, not unbiased PG.
Restored state, root and horizon distribution are identical in rule;
actual bank contents can diverge between arms as policy changes.

## Results

Trillium job 2978528, compute def-zhijing, 192 allocated CPUs, elapsed80s,
exit0. Source hashes verified nine files; all 50 original result artifact
hashes match. Four same-seed forks and original uniform suffix/full
switch/final weight+optimizer digests exactly reproduce previous council
runs. See scheduler evidence, source manifest and exact audit. All 3,325
saved example paths replay independently; every rewarded training and
evaluation episode also replayed independently at generation.

| Arm | Held-out barrier wins /4096 | Control /4096 | Moderate /10240 |
|---|---:|---:|---:|
| Ordinary | 131 | 1233 | 1955 |
| Uniform suffix | 312 | 1453 | 2420 |
| Uniform full | 569 | 1467 | 2010 |
| Adaptive suffix | 451 | 1206 | 1660 |
| Adaptive full | 758 | 1111 | 1778 |

Adaptive full barrier per seed [163,100,265,230], ordinary [17,11,99,4],
uniform full [173,165,55,176]. Aggregate improvement comes with moderate
and ordinary-control degradation; not universally superior. Adaptive
full beats uniform full only 2/4 representatives. The exact frozen audit
of all certified barrier states improves confidence in breadth while
remaining within one cyclic mathematical family.

| Arm | Exact mean 124 nonrepresentative heldout starts | Entry | Excluding historical group8 |
|---|---:|---:|---:|
| Ordinary | 14.99% | 21.07% | 16.12% |
| Uniform suffix | 17.23% | 24.60% | 17.12% |
| Uniform full | 19.19% | 32.37% | 19.32% |
| Adaptive suffix | 21.32% | 29.47% | 21.72% |
| Adaptive full | 25.91% | 35.93% | 26.48% |

Adaptive full per-seed exact means 14.35,24.71,34.43,30.13%, all above
ordinary 6.91,8.31,18.36,26.36%; three above uniform full
17.79,17.67,11.21,30.10%. This audit excludes original four heldout
representatives and separately removes historical group8 variants. All
starts remain same cyclic conjugacy family; no independent family claim.

Selector behavior across 9,600 branch groups over 4 seeds:

| Metric | Uniform suffix | Adaptive suffix | Uniform full | Adaptive full |
|---|---:|---:|---:|---:|
| Fresh successful suffix episodes | 59,188 |60,182|41,528|44,551|
| Mixed groups |1,785|1,747|2,647|2,865|
| Repeated state/depth groups |1,270|3,148|1,268|3,102|
| Distinct tested state/depth keys (within seed) |8,330|6,452|8,332|6,498|
| Distinct keys ever repaired |2,383|1,862|2,502|2,143|
| Mean source depth |31.86|32.04|32.16|31.75|

Adaptive full trades breadth for repeated attempts at empirically useful
states: slightly more successful and mixed groups, fewer distinct repaired
state/depths, substantially better unassisted barrier solving. This is
not explained by shallower suffixes. Adaptive suffix does not increase
mixed groups in aggregate, yet improves barrier solving; purely maximizing
mixed-score is not proven mechanism. The actual training bank logs did
not retain every specific event/age, so time-to-repair not inferred.

## Fixed-bank retrospective fresh-rollout diagnostic

[Pre-registered diagnostic](DIAGNOSTIC.md) after initial results, no extra
training. Constructed a new fixed bank for each seed from actual common
policy root failures, up to8 sampled failures per training root with one
uniform positive-depth snapshot each. All policies evaluate same bank;
32 fresh continuations per point and per checkpoint, exact residual
horizon. First common attempt and independent common repeat serve luck
control. All successful full-prefix/suffix traces independently verified.
This is a retrospective frozen diagnostic; not the actual chronological
training bank. No true archive-age data maintained.

582 snapshots (568 distinct root/state/depth across seeds), 550 produced
zero of 32 common fresh suffix wins. Repeat common yields only 3/550
points with any successful continuation. After policy changes:

| Policy | Previously all-fail snapshots now ≥1 successful suffix |
|---|---:|
| common repeat |3/550|
| ordinary final |73/550|
| uniform suffix final |75/550|
| uniform full switch |53/550|
| uniform full final |117/550|
| adaptive suffix final |101/550|
| adaptive full switch |82/550|
| adaptive full final |162/550|

161/162 adaptive-full revived snapshots were not repaired in common
repeat. Adaptive full revives 105 that ordinary final does not, ordinary
revives 16 that adaptive full does not, 57 overlap. Compared to uniform
full: adaptive-only74, uniform-only29, both88. Seed-grouped source
snapshots initially all fail / common repeat / ordinary / uniform full /
adaptive full: 42 187/1/48/40/74; 43 132/2/3/22/35; 44 139/0/20/30/33;
45 92/0/2/25/20. Initially all-fail snapshots cover34 distinct training
roots; repaired points cover common repeat2, ordinary17, uniform full23,
adaptive full25. Revival extends across many training roots, not just
the heldout historical gateway. All actions charged; 571,840 padded suffix
slots per frozen condition, actual common first555,887, repeat556,177,
ordinary final498,172, uniform full final501,487, adaptive full final479,276.
Source generation 176,634 actual primitive calls.

| Prefix depth | Initially all fail | Common repeat repaired | Ordinary repaired | Uniform full repaired | Adaptive full repaired |
|---|---:|---:|---:|---:|---:|
|1–16|112|0|35|55|58|
|17–32|135|0|20|33|62|
|33–48|156|3|13|23|33|
|49–63|147|0|5|6|9|

Earlier snapshots offer more residual search but adaptive full gains
across each depth stratum. Mean increase in archived prefix negative
logprob under final adaptive full relative to common: newly repaired
(excluding common repeat) +1.555 per action vs never repaired +1.170.
By depth strata above: +1.654 vs+.987; +1.588 vs+1.073;
+1.303 vs+1.305; +1.582 vs+1.173. Ordinary shows similar, stronger
relationship at every stratum. This is a candidate signal for choosing
points whose now-usable continuation is not accessible through the old
prefix under current policy, not causal evidence for surprisal priority.
No such policy was trained. NLL is post hoc and confounded by route
properties; it does not prove exact prefix probability equals access
probability (alternate approaches may exist).

## Conclusion

Terminal-outcome priority and retrospectively verified full-prefix
credit together yield stronger AC barrier capability than either matched
uniform branch baseline, with root-level unassisted final gains across
four seeds on all nonrepresentative same-family starts. However ordinary
control and moderate performance decline. The fixed-bank study shows a
large population of actual initial failed continuations later becomes
repairable beyond independent repeated sampling: adaptive full then
ordinary repairs 162 vs common repeat3 and ordinary final73. This supports
keeping failed experiences for later fresh rollouts rather than writing
them off, but other domains need not favor this particular selector.
No extra training after first panel.

Cross-domain council evidence (separate experiment tracks): CNOT H12
uniform full then ordinary 94.61%, mixed full 93.20%; sliding puzzle
uniform suffix 45.21%, adaptive suffix39.30%. This rules against calling
mixed-signal priority a universal improvement: concentrated repeated
sampling can sacrifice breadth and downstream competence, especially if
ordinary task dynamics are already learnable. The portable mechanism
is retaining failed native prefixes, requiring actual newly verified
suffixes before credit, and testing unassisted transfer; the selector and
credit schedule are hypotheses contingent on task. AC ordinary final
weights also match previous archived ordinary weights bit-for-bit
for all four seeds.
