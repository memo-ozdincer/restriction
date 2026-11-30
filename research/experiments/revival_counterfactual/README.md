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
