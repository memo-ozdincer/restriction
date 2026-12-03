# A one-word deficit opens fourteen disconnected plateaus on a published packing

We attempted to build 160 six-point blocks on 31 points with no three points shared by any two blocks. Brouwer’s table lists a 159-block construction and an upper bound of 217. We verified all 12,561 pairs of the published construction. Our searches found no 160-block construction. [Bounds, row for A(31,8,6)](https://aeb.win.tue.nl/codes/Andw.html#d8) · [Published code](https://aeb.win.tue.nl/codes/cwc/d8/a31.8.6.159H)

## What the interventions can actually reach

Allow a solver to replace any one block by any legal new six-subset, however remote. Start with the 159 published blocks. There are **exactly 7,008** reachable labeled 159-block codes, connected by **37,168** undirected exchanges. None accepts another block. At most ten original blocks differ in any reachable code. A set of 148 original blocks remains fixed throughout this entire component. The other 11 positions range over a pool of 136 individually eligible words. We checked all 736,281 six-subsets for possible escapes; two separately written enumerators agree on the full component size and edge count. [Primary traversal](plateau.json) · [Independent check](audit.json)

Now remove one block, exchange another at size 158, and restore size 159 with an insertion. There are exactly 86 distinct legal endpoints differing from the published seed in two blocks. Seventy already occur among the original 7,008. The remaining 16 lead to **14 additional disconnected, labeled components**, totaling **211,756** states. For eight of the 16 endpoints, no relabeling of the 31 points could yield *any* of the original 7,008 states: the endpoint’s sorted point and pair incidence counts differ from those of every original state. A new component of a different size also cannot be isomorphic to the original under point permutation. [Census of two-word edits](audit.json) · [Every new component](components.jsonl)

| Component size | Number of newly reached components |
| ---: | ---: |
| 1,248 | 1 |
| 4,160 | 1 |
| 5,120 | 1 |
| 7,008 | 9 |
| 44,140 | 1 |
| 94,016 | 1 |

The largest new component is reached in three elementary actions. Delete the first old block, replace the other old block by the first new block, and then insert the second new block. Both intermediate codes remain legal and have 158 blocks. The four old/new intersections have sizes 3, 5, 4 and 3; a replacement of either old block while keeping the other would be illegal. All block coordinates and independently replayed checks are saved. The minimum necessary drop is exactly one word because the complete zero-deficit component excludes the endpoint. [Actual blocks and trajectory](replay.json)

We then **exhausted** single exchanges and free additions from every one of the 211,756 newly reached states. None admits a 160th word. In a population-weighted sample of 512 distinct states from those components, we also checked every way to remove two words and add three; again there was no gain. For a two-for-three gain, at least one new word must have two blockers in the starting state. Otherwise two of the three must share a sole blocker and already permit one-for-two there, contradicting the exhausted neutral-component check. The verifier tests all such doubly blocked words and the associated triples. That last result is a sample. We have not ruled out additional repeated two-word exchanges, other constructions or a larger code. The permissive walk reached distance 37 at size 158, but neither relaxed walk newly matched the benchmark at such a distance. Distance traveled alone would have exaggerated the discovery. [Sampled second releases](second.json) · [Walk replays](replay.json)

## Why the census is complete

Given a tentative set of original blocks considered fixed, enumerate all six-subsets. A new word conflicting with at least two fixed blocks cannot enter in one exchange. Those conflicting with exactly one are explicit tests for a previously frozen block becoming replaceable. All others form the internal candidate pool. BFS over internal selections checks each candidate’s live conflicts at each state. Zero conflicts would be a free improvement; exactly one gives a legal neighboring state. Whenever an exterior candidate can enter, widen the mobile set and repeat from the original state. A traversal with no escape and an empty work queue proves closure. Every new-component traversal completed under its registered 100,000-state cap. The second implementation indexed covered triples instead of using population counts and represented changed selections as Python sets. The same algorithm validated original closure twice; new-component totals come from the independently implemented frontier traversal with exact seed and endpoint replay.

## Independent constructive attempt

The published neighboring 30-coordinate code contains 125 transversal blocks of a strength-three orthogonal array. We retained an equivalent 125-block array and tried to construct a new, completely free remainder with coordinate 31. Any added block can touch at most two of the six five-point groups, leaving exactly 6,906 candidates. In 64 seeds uniform greedy reached at most 153 total and maximum compatible degree reached at most 151. Exhaustive weighted clique search over candidate orbits invariant under cyclic shifts of the six groups reached exactly 155 in 1,455,675 recursive calls. We constructed and checked all pairwise distances of that witness. The cyclic restriction is imposed by us. No upper bound of 155 applies to the full unconstrained augmentation problem. [Neighboring source](https://aeb.win.tue.nl/codes/cwc/d8/a30.8.6.155) · [Orbital witness](cyclic6.txt)

A separate template attempts 24 ordinary 3+3 blocks and 12 3+2 blocks using the 31st coordinate. This would produce 161. The weakly constrained 3+3 matching solver ruled out the full 161 in all 32 sampled fresh-block templates. All 32 searches for 160 under those templates hit the conflict budget, so these are unresolved. The first fixed-schedule annealer retained six excess intersections. Direct blocker-set repair at the published 159 was also negative in 38,847 sampled or exact masks, with the size-7/8 searches limited to candidates initially blocked by at most six words. No claim of novelty in coding theory or a learned search advantage. The result that survived was the exact component boundary and the exact failure of its new states to accept one more word. [Registered chronology](PLAN.md) · [SAT outcomes](matching.jsonl)

## Reproduction and accounting

Base b5f34056 with simultaneous unrelated work, local Apple arm64 CPU. The Trillium CPU SSH alias rejected noninteractive authentication. C++17, Python, NumPy and python-sat/CaDiCaL for the bounded template solver. No training, checkpoints or accelerator. The source code is given as hexadecimal blocks, indexed from the low bit. Data SHA-256 3e16e45fa6e6e6a35c1113105690a671203232a857de1240c5daf931f4b23a94. The following commands recreate the component discovery and independent checks inside this directory.

```sh
clang++ -O3 -std=c++17 -mcpu=native frontier.cpp -o /tmp/rrl-code-frontier
clang++ -O3 -std=c++17 -mcpu=native frozen.cpp -o /tmp/rrl-code-frozen
python3 plateau.py
python3 audit.py
python3 components.py
python3 second.py
python3 replay.py
```

To regenerate the discovery walks, build walk.cpp and run it with (seed, relaxed, steps) for seeds 20261203 and 20261204, modes 0 and 1 and 2048 steps, supplying published31.txt on stdin. The files walk-SEED-MODE.txt save every removed and inserted word. For orbital search run orbits.py 6, compile clique.cpp and pipe orbits6.txt to it with argument 20000000. For direct preliminary repairs run compiled blockers.cpp on published31.txt and pipe output to repair.py. search.cpp takes seed 20261203. greedy.cpp runs both constructive baselines; matching.py runs the SAT templates. Costs, censored conditions and raw outputs for each procedure are preserved. Source data came from the URLs above; records can change.
