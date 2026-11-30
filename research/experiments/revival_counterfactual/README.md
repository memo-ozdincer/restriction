# Maturation vs redundant repair: exact AC counterfactual

The existing revival finding is not by itself evidence of a new reasoning
method. In this deterministic Markov environment, the same state and
remaining horizon has the same continuation distribution regardless of
its history. An old prefix may add no useful information; a new policy
may simply arrive at its endpoint faster. Conversely the continuation
may be genuinely acquired while the approach is now unlikely to arise
naturally. These are distinguishable.

The [registered plan](PLAN.md) evaluates exact finite-horizon recurrences
under saved common, ordinary-final and adaptive-full-final policy weights
on the 582 genuinely failed source snapshots in the parent experiment.
The subset of 550 initially zero-hit snapshots is diagnostic only. The
original failed path and old prefix were independently replayed. The
loop-erased prefix removes literal state cycles and is independently
replayed. Graph hash matches previous experiment; 350,356 states.
Numerical probabilities use normalized float32 network outputs and
float64 sparse recurrence (not Monte Carlo).

## Main results

On the 162 initially zero-hit snapshots eventually repaired by adaptive
full revival, the following are medians:

| Metric | Common | Adaptive final |
|---|---:|---:|
| Exact same-state continuation success (remaining horizon) | 7.42e-7 | 82.48% |
| Root-to-snapshot occupancy at historical depth | 22.65% | 0.00230% |
| Probability of actual exact archived action sequence | 4.11e-4 | 7.45e-15 |
| Best earlier/equal snapshot occupancy at a single time | 35.80% | 2.71% |
| Upper bound on any earlier/equal arrival (sum of occupancies, capped) | 100% | 5.32% |
| Root success | 7.06e-6 | 97.99% |

150/162 old prefixes contained literal state cycles, median length21.5
versus loop-erased3. Late continuation success at the loop-erased
depth rises to median97.39% rather than82.48%; old prefix can waste
horizon. Exact action-sequence rarity vastly overstates forgotten
mathematical approach. Even very low historical-depth occupancy can
mean the new policy moves past the state sooner.

However, there are genuine endpoint-scarce cases: 134/162 satisfy exact
late q>=.1 and at least10-fold common q. Of these, 95/134 have
historical-depth occupancy <.001 and at least10-fold decline; 27/134
are <.001 at all earlier/equal *single* times, and 19/134 have even
the union upper bound <.001. 41/134 have union upper bound on root
successful paths through the state at any earlier/equal time <1%.
These bounds are not disjoint causal contributions across snapshots.

105 adaptive-only repairs (not ordinary-final sampled repair): median
common q1.26e-7, ordinary q3.70e-8, adaptive q70.93%. 83 clearly mature
q, 18/83 also scarce at every earlier/equal single time,11/83 scarce
even in the union upper bound. Old paths may actually open an unusual
section of the state graph, but the fact the late model can already solve
the whole root through another route does not imply these portions are
indispensable.

## Intersection with an independent structural trajectory audit

Strict pattern audit retains >=3 old loop-erased prefix edges in actual
repaired path, higher NLL on these specific retained edges under late
policy, and lower NLL of new sampled suffix. 40 adaptive repaired keys
qualify. 24 of these have exact maturation q>=.1 and >10x common q;
16/24 historical-depth suppression,10/24 same-state occupancy <.001
at every earlier/equal single time,6/24 even union bound <.001.
10/24 have union upper bound on successful root-path fraction through
the state <1%.

Six examples (seed, original bank index) with mature q and rare endpoint
even allowing earlier alternative arrivals:
(42,8) q74.65%, (42,120) q12.82%, (42,128) q21.84%, (42,131)
q95.47%, (44,43) q84.47%, (44,79) q35.35%. See summary.json for full
metrics, cross-referenced pattern-audit records and native paths.
These support an operational version of complementary maturation:
old nontrivial choices (not merely wasted cycles), presently scarce
same-state access, newly acquired reliable continuation. They do not
prove semantic novelty or unique solution necessity. The thresholds
are descriptive; the finite-state audit has no notion of mathematical
beauty. The captured endpoint may itself be cut by later backtracking,
so even retained old edges plus rare endpoint does not necessarily
mean the entire archived prefix is indispensable.

## Causal limits

This audit cannot tell whether training with immediate repairs instead of
a persistent archive would produce the same capabilities. It is a frozen
policy comparison, not a training intervention. It also cannot establish
if useful archived routes are preferable to already-successful new
strategies. A direct timing panel compares fixed identical failure bank
early vs delayed, with matched total rollout budget and final native
specialization; see PLAN.md.

Of the six rare-endpoint examples, three retain **all** old loop-erased
prefix moves in the completed trajectory:

| Seed,index | Retained old prefix | Mature q | Mature root success | Upper bound successful paths through endpoint by old depth |
|---|---:|---:|---:|---:|
|42,120|8/8|12.82%|98.87%|2.15e-11|
|42,131|10/10|95.47%|96.26%|7.10e-6|
|44,79|12/12|35.35%|97.99%|4.55e-5|

The especially compelling 42,131 example has 51 raw prefix steps,
10 productive loop-erased steps, and 13 steps in the entire repaired
loop-erased route. It has reliable late continuation from the
archived endpoint and near-absent ordinary access by its historical
time. Yet the same root is solved with 96.26% probability through
other routes. This is distinct executable solution diversity, not
evidence that revival is necessary for this already-solved root.
Training to restore the alternate route could help elsewhere or
interfere with the successful new route; neither follows merely
from its existence.

Important: "any earlier/equal arrival" is through the original archived
depth only, where enough horizon remains to complete the archived
continuation. It does not bound arrivals after that time, when
insufficient time might remain.

## Causal timing panel (job 2980953)

A fixed failure bank permits a direct, modest intervention on **when** to
revive, independently of the prefix-credit rule. All arms reconstruct the
same 600-update common learner on the cluster, byte-match its previously
saved weights, and match its prior optimizer digest. Each proceeds for
three 300-update blocks A/B/C. Ordinary is an independently matched
comparison, not the ordinary model from the earlier audit. Early uses
revival in A; late uses revival in B. C is always ordinary. No evaluation
outcome is used to select bank entries. All branches produce native
terminal-verifiable trajectories under the original horizon. The source
bank captures up to eight uniformly sampled failures from 32 rollouts for
each of 38 training roots, then samples a uniform historical depth within
each failure. Across four seeds, 582 saved snapshots, 176,634 actual
capture moves (51,027/42,467/41,118/42,022), 311,296 padded source slots;
this capture is shared. The source is historical and reused, not new
rollouts or a hidden solved trace. Each arm schedules 58,982,400 padded
post-fork slots (four seeds); each revival block has the same 2,910 source
groups, 93,120 fresh suffix proposals, and 3,056,736 historical prefix
moves. The early/late source choices and block-local task schedule match.
Actual move counts differ because of terminal stopping.

| Arm | A barrier | B barrier | C barrier | C control | C moderate | Actual post-fork moves |
|---|---:|---:|---:|---:|---:|---:|
| Ordinary | 2.85% | 1.40% | 2.36% | 20.75% | 13.95% | 30,451,441 |
| Early suffix | 0.40% | 4.64% | 2.38% | 25.72% | 11.98% | 28,555,776 |
| Late suffix | 2.85% | 6.85% | 6.47% | 21.13% | 15.66% | 29,133,400 |
| Early full | 4.49% | 6.00% | 7.83% | 29.86% | 15.39% | 28,172,934 |
| Late full | 2.85% | 3.67% | 3.73% | 20.14% | 16.00% | 29,509,311 |

Final root probabilities by seed, each cell barrier/control/moderate (%):

| Arm | 42 | 43 | 44 | 45 |
|---|---|---|---|---|
| Ordinary | 0.09/24.99/11.93 | 0.41/24.79/24.45 | 0.16/24.94/9.19 | 8.79/8.27/10.24 |
| Early suffix | 0.00/25.00/10.39 | 0.14/24.60/17.36 | 0.92/49.76/10.13 | 8.47/3.53/10.02 |
| Late suffix | 0.00/25.00/15.02 | 0.02/24.29/20.06 | 1.00/24.98/17.37 | 24.87/10.23/10.17 |
| Early full | 18.83/25.00/14.50 | 0.06/49.35/22.79 | 0.38/0.00/14.25 | 12.06/45.08/10.02 |
| Late full | 0.00/25.00/12.01 | 0.33/24.22/21.83 | 2.30/24.96/20.11 | 12.28/6.36/10.05 |

Same 300 ordinary updates since revival (early B vs late C): suffix
4.64% vs 6.47%; full 6.00% vs 3.73%. Equal total schedule (early C vs
late C) gives 2.38% vs 6.47% and 7.83% vs 3.73%, respectively. Thus late
beats early with suffix-only credit but not with full-prefix credit,
although the suffix gain is mostly seed 45. Equal total schedule means
unequal post-revival consolidation (600 vs 300 updates); equal age
comparison means unequal prior ordinary training. Neither isolates age
from the intervening learner's changed capabilities.

| Arm | A mean archive q | B mean archive q | C mean archive q | Branch wins | Unique repaired |
|---|---:|---:|---:|---:|---:|
| Ordinary | 2.56% | 6.48% | 8.78% | — | — |
| Early suffix | 2.69% | 8.45% | 10.77% | 11,373 | 59 |
| Late suffix | 2.56% | 5.54% | 8.45% | 14,201 | 69 |
| Early full | 3.54% | 9.04% | 11.96% | 10,417 | 69 |
| Late full | 2.56% | 2.81% | 4.98% | 10,888 | 68 |

Archive q here is the mean exact continuation probability of snapshots
with zero initial sampled successes (a diagnostic subset, never used in
training). Common mean is 0.0227024%. Delaying suffix revival increases
observed winning continuations from 12.21% to 15.25% (all four seeds);
full-credit increases 11.19% to 11.69% (two seeds). The newly available
terminal outcomes are genuine: maturation can enrich repair opportunity,
without any repair labels or supplied suffix. More winning branches does
not guarantee more durable root learning. Neither timing nor source-bank
revision is a universal improvement; this is a four-seed discriminating
pilot, not a significant superiority claim. Early-versus-late full
credit points in the opposite direction from suffix-only credit.

Trillium def-zhijing job 2980953, node tri0061, 192 allocated CPUs, 76 s,
exit 0. All 14 staged input checksums and 64 output checksums verified.
Independent direct-transition recurrence verified all 20 final policies'
root and archival probabilities from raw saved weights, maximum absolute
error <4.04e-8 (local vs cluster arithmetic), see `verify_timing.py` and
`verification.txt`. `timing_summary.json` and `timing_results` retain
per-seed exact results and model checkpoints. Initial local smoke tested
one block update for integration only after cross-platform byte equality
failed; actual experiment preserves strict equality, documented D-173.
