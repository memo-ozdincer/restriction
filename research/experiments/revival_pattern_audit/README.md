# What actually matures? Structural audit of old prefixes and fresh solutions

No new training. See [registered plan](PLAN.md). Replayed the 582 AC fixed-bank rows using frozen common, ordinary-final, uniform-full-final and adaptive-full-final policies with the original batch, seed and row order. All recorded hit counts match exactly (0 mismatches in all 16 seed/arm combinations). Every successful joined trajectory independently checked by native free-word operations. Restricted below to 550 source snapshots that originally had 0/32 fresh common suffix wins. Each row is the first verified successful continuation for a snapshot, so repeated successful suffixes at the same point do not inflate the structural count.

## Old path loops versus surviving old steps

Chronological loop erasure deletes every segment between two occurrences of an identical complete state; remaining edges always constitute a valid native path. To determine whether a mature repair really uses the old prefix, tag edges with their original time index, erase loops across the *whole joined path*, and count surviving edges with indices before capture depth. This is stronger than raw action overlap, but remains structural rather than a semantic mathematical-method claim.

| First repaired snapshot | Common repeat | Ordinary final | Uniform full final | Adaptive full final |
|---|---:|---:|---:|---:|
| Count | 3 | 73 | 117 | 162 |
| Mean raw prefix length | 43.67 | 20.19 | 20.55 | 22.62 |
| Mean old loop-erased prefix length | 14.00 | 3.95 | 3.60 | 4.13 |
| Mean retained old edges after full path loop erasure | 13.67 | 2.74 | 2.38 | 2.75 |
| Retains at least 1 old edge | 3 | 51 | 78 | 123 |
| Retains at least 3 old edges | 3 | 33 | 42 | 60 |
| Retains every edge of a nonempty erased prefix | 2 | 31 | 47 | 69 |
| Returns to original root after capture | 0 | 16 | 28 | 31 |
| Mean repeated state visits in original failed path (65 states) | 39.0 | 52.51 | 53.74 | 52.85 |

Many failures are repetitions, not lost elegant arguments. Some are legitimate
old approach steps followed by wasted motion. Successful continuation can
retain a meaningful old branch, eliminate its obsolete portion, or discard
it entirely. Nearly 20% of adaptive repaired examples actually return to the
original root after capture, so the number of repairs by itself greatly
overstates old-method retention.

## Probability of old and new behavior under old and mature policies

For each repaired point, score the same actual action sequences under the
saved early common and corresponding mature policy. NLL is per primitive
action (natural log); lower means more likely.

| Mean NLL across first repaired paths | Ordinary early→final | Uniform full early→final | Adaptive full early→final |
|---|---:|---:|---:|
| Raw historical prefix | 0.476→2.843 | 0.434→1.958 | 0.432→1.989 |
| Fresh verified suffix | 2.191→0.139 | 1.735→0.318 | 2.134→0.321 |

The raw prefix NLL rise is partly desirable abandonment of old loops.
A stricter definition of cross-era recombination: **at least three actual
old edges survive whole-path loop erasure, the same surviving old edges
become less likely per action, and the actual new suffix becomes more
likely per action**. This holds for ordinary 18/73, uniform full 21/117,
adaptive full **40/162** (40/550 original initially all-fail points). The
stricter surviving-edge analysis supersedes the 49/162 exploratory count
that scored the entire erased prefix, including edges subsequently undone.
This is evidence of temporal recombination, not proof that an entire old
method was forgotten.

## Is the whole route already naturally executed?

For each source seed/root represented by repaired points, sample 128 fresh
ordinary-root trajectories under each mature ordinary and adaptive-full policy.
Use only independently verified wins and compare loop-erased **state** routes,
not merely action n-grams. This is a fixed finite sample bank: absence is not
impossibility or proof of novelty.

| First repaired route | Exact match in ordinary-root success bank | Exact match in adaptive-root success bank |
|---|---:|---:|
| Ordinary repaired 73 | 55 | 22 |
| Uniform-full repaired 117 | 13 | 15 |
| Adaptive-full repaired 162 | 20 | **114** |
| Adaptive strict cross-era combination 40 | 3 | 10 |

Of the strict adaptive 40, 23 had any ordinary root successes at all,
so comparison to an empty ordinary success bank is not evidence of
novel mathematics. Of 162 adaptive repaired routes, 114 can already be
generated naturally by the adaptive mature policy, which strongly
distinguishes terminally successful archive use from a purely assisted
capability. A concrete example below shows why an exact archived point
may be rare while the loop-erased repaired route is frequently executed:
the continuation can undo an obsolete piece of the old approach.

## Native AC examples (uppercase = inverse)

These are illustrative post-hoc examples, not a random representative sample.
All arrows are individual native operations; omitted interior states in the
display are archived in result JSON. The full source paths were genuine
failed *frozen common* root episodes, not exact historical training-bank
records.

### Example A: meaningful cross-era composition (seed 44, bank index 43)

Root presentation relators `(XXyxy, xyXYY)`. Common policy's 25-step
historical prefix loop-erases to seven edges:

| Stage | Relators |
|---|---|
| root | (XXyxy, xyXYY) |
| old 1 | (yXXyx, xyXYY) |
| old 2 | (yXXyx, yXYYx) |
| old 3 | (XXyxy, yXYYx) |
| old 4 | (XXyxy, XYYxy) |
| old 5 | (XXyxy, XYYYxx) |
| old 6 | (XXyxy, YYYx) |
| old 7, archived state | (yXXyx, YYYx) |
| new continuation undoes old 7 | (XXyxy, YYYx) |
| new 1 | (XXyxYYx, YYYx) |
| new 2 | (XXyxYYx, YYxY) |
| new 3 | (XXyxYYx, YxYY) |
| ... | ... |
| new | (Y, YYx) |
| ... | ... |
| new | (XY, Y) |
| goal | (X, Y) |

Six of seven erased old edges survive the full repaired trajectory,
despite the final old step being undone. Raw joined length 25+29=54,
loop-erased length 34. The six old surviving edges' per-action NLL
increases from 1.324 to 1.475, while actual new suffix NLL drops from
0.786 to 0.034. Initial 0/32 suffix wins become 22/32. In the independent
[exact counterfactual audit](../revival_counterfactual/results.json)
common continuation probability is 5.48e-6, ordinary mature 4.60e-9,
adaptive mature 84.47%; root solve probability common 9.88e-7, ordinary
4.03e-6, adaptive **98.77%**. Even the adaptive policy has probability
at most 3.25e-5 of reaching this exact archived state across the earlier
arrival window (union bound); it has found another approach or shortcut.
128 fresh root samples: ordinary 0/128, adaptive127/128. Every surviving new
suffix edge appears in adaptive root-winning sample routes, but the exact
whole repaired path does not. Therefore a meaningful piece of old approach
survives, yet its final obsolete detour is removed, and newly acquired
behavior completes it.

### Example B: partial preservation and direct spontaneous route match (seed 42, index 8)

The 41-step prefix erases to five edges from `(YXyyx,xYXXY)`:
`(XyyxY,xYXXY) → (XyyxY,YXXYx) → (XyyxY,XXYxY) →
(YXyyx,XXYxY) → (xYXyy,XXYxY)`.
The new continuation eliminates the last two old edges, preserving the
first three, then reaches `(XyyxY,XXYYYx) → (XyyxY,XYYY) → ... →
(yyxyy,y) → ... → (x,y)`. Whole loop-erased path 19 edges. Surviving
prefix NLL 1.136→1.150, actual suffix NLL 3.652→0.164. Exact common
snapshot q 1.40e-7, adaptive q74.65%; ordinary root q2.26e-10 vs adaptive
root97.58%. Adaptive probability to ever visit exact old endpoint before
deadline bounded by 0.000372 over earlier window, yet this repaired
loop-erased route is observed exactly in the adaptive root sample bank.
It is not necessary to reacquire every old state: preserve useful
structure and delete the obsolete part.

### Example C: mature but redundant detour (seed42, index131)

Root `(xYXX,Yxy)`. Archived 51-step prefix erases to ten retained edges
ending at `(xYx,x)`. Following three new moves gives
`(xY,x) → (xYX,x) → (Y,x)`. All ten old edges survive.
Surviving prefix NLL0.307→1.771; suffix NLL5.933→0.053; exact
common suffix q8.69e-6, adaptive95.47%, current arrival probability
upper bound7.02e-6. But ordinary mature already solves root99.96% and
adaptive96.26%; the old route is a lengthy alternative to a root
whose exact shortest path is only three moves. Thus even dramatic
temporal recombination and rare endpoint do not establish useful or
efficient mathematics on their own.

### Example D: a forgotten loop should stay forgotten (seed42, index158)

Historical 26-step prefix from `(yyxYx,yx)` returns to its starting
state and erases to zero edges. Mature suffix solves in six steps, with
the exact whole erased path already present in both ordinary and
adaptive root banks. Raw prefix NLL0.221→2.008. This is simple repair
of a previously failed problem; reinstating the old raw path would
train obsolete loops rather than mathematical insight.

## CNOT corroboration (actual logged training events)

At H12, key=(seed, root, depth, state). Restrict to **first successful
group** preceded by an earlier-update zero-hit group, no earlier positive.
Each saved representative source+suffix independently replayed using
the complete 16-input truth table. Counts are slightly narrower than the
previous chronology metric (excludes prior positive→zero→positive and
same-update events). Loop erasure separately applied to source prefix
and full path.

| Selector/credit | First-positive keys with earlier zero | Retain ≥3 old edges | Mean retained old edges |
|---|---:|---:|---:|
| Uniform |16|15|4.56|
| Uniform full |36|33|4.33|
| Mixed |3|2|4.00|
| Mixed full |4|3|4.00|
| Drift |40|29|3.60|

Uniform-full mature first-positive paths have mean4.33 surviving old
edges and mean10.69 total loop-erased path length, compared to 3.02
and 8.38 for the 4,780 first-positive keys never observed zero.
They tend to have larger source depth and distance, so this is not
an identified causal effect of prior failure. All 36 have a non-root
archive point. Historical capture policy weights and complete failed
suffix not archived here, so we cannot test old-prefix likelihood
or exact old-vs-new solution structure in CNOT as rigorously as AC.
Drift matures more keys than uniform full but gives lower root
performance; do not equate quantity of mature repairs with utility.

## Conclusion

Maturation is best treated as a *temporal interaction* rather than
semantic repair of a known erroneous solution. A point's continuation
can become likely under a later learned policy; some old approach
edges survive, some get undone, and the resulting route may be naturally
executed or remain an unnecessary alternative. Ordinary RL itself
produces real recombinations. The archive intervention makes more such
recombinations accessible (40 strict examples vs18 ordinary, more
spontaneously reproduced adaptive paths), but the analysis does not prove
the raw historically failed trajectory should always receive credit.
Preservation vs loop deletion and endpoint reachability are critical to
avoiding interference with newly learned behavior. The experiment cannot
yet distinguish genuinely new abstract mathematical principles from
different primitive routes. A promising next test is credit for only
surviving trajectory structure (with no process reward or preferred
mathematics), versus full raw prefix and suffix-only credit, while
preserving independent verification and matched compute. Yet loop
erasure is valid only for a completely observed reversible/Markov
state, not naively for text reasoning.
