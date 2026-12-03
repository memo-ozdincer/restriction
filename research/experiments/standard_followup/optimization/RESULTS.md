# Three optimization trajectories and a transfer to binary code design

**Retain two exact failure cases for studying acquisition.** On DIMACS hamming8-4 two frozen policies picked the only one of 35 legal words that immediately ended the construction. On a 20-vertex MIS graph several locally maximal sets are separated from every improvement by a true loss of feasibility-preserving objective value. Cheap classical controls succeeded on both tasks. The previously interesting G55 valley decomposes exactly into three productive vertex flips and 124 other endpoint differences with a net contribution of zero. The learned TSP policy can find a productive uphill combination, with strong dependence on how an identical tour is written. No evidence here calls for GPU scaling.

## DIMACS Hamming codes

Frozen constructive MIS models trained on cubic graphs with 8, 12, 16 and 20 vertices were given conflict graphs of six standard Hamming clique instances. The binary files in dimacs/ were decoded independently cell-by-cell and every edge was checked against the codeword distance. Codeword order never enters the learned features. Every graph has four new random feature assignments and the four original training seeds. Every code met its pairwise distance requirement and was maximal under single insertion. The reduced sparse implementation and a dense implementation returned identical trajectories on seed42/draw0 on all six graphs. [DIMACS graph challenge inputs](https://archive.dimacs.rutgers.edu/pub/challenge/graph/benchmarks/clique/)

| Binary word width, minimum distance | Learned size, 16 runs | Minimum-degree, 4 draws | Fixed lexicographic | Fixed random-feature priority, 4 draws |
|---|---:|---:|---:|---:|
| 6, 2 | 32 every time | 32 | 32 | 17–32 |
| 8, 2 | 128 every time | 128 | 128 | 68–77 |
| 10, 2 | 512 every time | 512 | 512 | 230–272 |
| 6, 4 | 2–4 | 4 | 4 | 2–4 |
| 8, 4 | 4–16 | 16 | 16 | 8–12 |
| 10, 4 | 18–34 | 32–36 | 32 | 18–27 |

The distance-two upper bound is exactly half the binary words because words differing only in their last bit form forbidden pairs. Parity attains the bound. On hamming8-4 seed42/draw0 chose words 134, 120, 211, 45. The first three kept 35 legal fourth words. Exhaustively solving all 35 residuals found 18 choices with maximum final size nine, four with seven, twelve with six and exactly one with four. The actual choice 45 was the unique dead end. Seed43 made the identical four choices on this feature draw. Both seeds ended at size four on every draw. Ordinary min-degree from the very same prefix of three produces nine. Seed45 reached sixteen on every draw. Drawing the second word at distance seven from the first already reduced this run's performance under the classical completion, but it still left a nine-word solution. See every action and conditional optimum in code_seam.json. This is a tractable failure to revisit with training; it does not show that ordinary RL cannot learn this task.

### Why that unique error was easy to obtain and easy to reverse

The four words form an affine plane over the binary field: 134 XOR 120 XOR 211 equals 45. Translating the first word to zero and permuting coordinates that agree on the other two words partitions the 35 candidates into four orbits. Their conflict degrees are 17 (18 candidates), 22 (12), 25 (4), and 34 (only 45). Hence the maximum-degree rule uniquely picks the dead end. A minimum-degree choice permits nine words. Seed42/43 gave word 45 unique first rank even after setting all random features to zero. Under native features all 35 logits were distinct; their winning margins were .541/.321.

In training, live conflict degree divided by three ranges from zero to one. Here it reaches 34/3 at the decision and 92/3 at the root. In a post-discovery diagnostic, divide by maximum live degree (floor denominator one) at each step, holding every weight, seed, legal option, and other feature fixed. All four models now rank the fatal word **last** at the fixed decision. Replaying entire instances raises the distance-four 6-bit code sizes to four in all runs, and 8-bit sizes to sixteen in all runs. The 10-bit sizes rise from 18–34 to 32–36, in the same range as the cheap minimum-degree baseline. All distance-two parity scores remain exact. These are matched same-instance diagnostics; the rescaling was chosen after seeing the failure and needs independent problems to support a broader training claim. See affine.json and scaled_codes.json.gz.

## Exactly what crossed the G55 valley

Archived seed42/draw3 reached cut 10021 at tick 293, declined to 10013, and first exceeded 10021 at tick 377. The earlier audit proved exact two-flip local optimality. Seven connected triples out of 62,700 independently raise the initial cut. During those 84 calls precisely one of these seven was ever flipped jointly, vertices 991, 2910, 3801. They were jointly flipped at tick 329, when the actual total was still 10017. Break the 127 endpoint changes into connected components in their induced graph. The only nonzero gain is the same triple, worth +1. The 120 isolated vertices and two independent pairs each contribute zero. There are no cross-component edges, so this decomposition is exact. An independent replay reaches the same total of 10022 by flipping 3801, 991, 2910 in that order, with costs 10021, 10021, 10021, 10022. The sequence proves that the observed long valley was optional.

Rank the triples by low summed absolute native readout margin at tick 293. This one ranks 239/62,700, other genuinely improving triples rank as poorly as 35,829. The sum of their individual objective changes puts all seven in one tie occupying ranks 197–631. Accounting for their internal edges gives exact score and ranks 1–7 for free once these triples have been enumerated. Cull the learned-margin retrieval hypothesis. The historical scalar control independently escapes the cut. No assumption about training gradients is necessary to explain this trace. See g55_components.json and g55_triples.json.

## MIS has two different kinds of complete replacement

Across 512 historical learned endpoints, 86 missed maximum size, representing 63 distinct graph/set pairs. The min-degree baseline missed 29 of 128 independent graph/draw endpoints. Exact enumeration gives **nine** learned misses on graphs 30–31 where a larger set requires abandoning all eight current vertices. For graph30, one shortest neutral route from set mask 162400 needs nine swaps to reach a state admitting an addition; the probability of getting there by uniform legal swaps is 4.92% within 32, 35.58% within 128. Exactly one fresh minimum-degree solve with uniformly random ties succeeds with probability 31.56%.

Across the union of both constructors there are 80 unique misses. Seven, all on graph31, cannot reach ANY improvement through any number of one-for-one swaps without losing cardinality. Four of those seven require replacing all eight selected vertices to make nine. For each of the seven, allowing a temporary deficit of exactly one vertex permits a shortest path of nine or ten actions consisting of additions, removals and exchanges. A single deletion and greedy immediate refill has zero chance to improve. A fresh minimum-degree solve already succeeds with probability 34.38%. The ordinary starting distribution therefore has quite good access even though these specific endpoints are trapped.

Unassisted learned success was 426/512 = 83.2%. Up to two-out/three-in local exchanges give 438/512 = 85.5%. Baseline minimum-degree gets 99/128 = 77.3% alone and 110/128 = 85.9% with the same repairs. Local exchange existence/selection was evaluated through exhaustive independent-set catalogs, useful only on these small sizes. Retain the geometry distinction and cut any claim of a new efficient solver. mis_exchanges.json, mis_neutral.json and mis_release.json capture individual sets, swap sizes, best routes and absorption probabilities.

## TSPLIB: where can a first mistake lead?

Four fresh strict-descent roots on each of five actual TSPLIB instances, including two unseen instances. At each, enumerate every first 2-opt kick and then run ordinary steepest 2-opt descent. Apply the very same test again after the model's most likely first action. In all 49,868 first routes and 49,868 second routes, deterministic repair used the same original physical encoding and row-major ties. The frozen policy is the original seed44 linear rule. The table gives mean probability of ending below the strict root after one sampled first kick and deterministic descent. Entropy matching changes the gain-only temperature per state. Within-gain matching shuffles probabilities analytically among actions with exactly equal immediate integer costs. The latter has little discriminatory power in cases such as pr76 with many distinct kick costs.

| Instance | Frozen model | Gain10 | Entropy-matched gain | Within-gain match | Blind uniform | Prespecified geometry rule |
|---|---:|---:|---:|---:|---:|---:|
| eil51 | .914 | .395 | .281 | .592 | .021 | .441 |
| berlin52 | .097 | .276 | .191 | .091 | .008 | .135 |
| st70 | .489 | .173 | .191 | .241 | .007 | .192 |
| pr76, new | .036 | .279 | .331 | .036 | .009 | .297 |
| kroA100, new | .860 | .243 | .280 | .616 | .004 | .397 |

The geometry rule gives equal unit weight to the two cross-diagonals in addition to gain10. On kroA100 draw1, 42 of 4,850 candidate kicks improve. One alone gets 94.35% native mass and takes 22880→22913→22584. On pr76 all four favorite first moves are undone immediately by descent. This kills a universal first-kick advantage.

Berlin52 draw1 initially prefers a kick (8044→8085) that a steepest descent would immediately undo. Its next proposed move goes UP to 8169, replaces three original edges across the first two moves, then descent reaches 7891. This second move had probability .912. From the intermediate state all improving continuations carry .969 of its probability, while gain-only with the immediate inverse excluded gives .174. On all 104 encodings of that exact physical intermediate tour (all choices of starting city and both directions), the very same frozen model places between .002 and .970 probability on improving outcomes, median .068. Only the input encoding changed, while repair and endpoints remained fixed. Thus the single action sequence is reproducible but the striking degree of preference is fragile.

Exhausting 80,704 distinct proper 3-opt reconnections on this root, including adjacent cuts, the lowest immediate cost was 7996 and its descent stayed there. With descent on all candidates, 5,289 improve and 1,996 reach at most 7891, with best 7542. This exhaustive classical comparator charged 320,201 candidate sweeps and supplies an access/quality reference, not an equal-cost contest. The prior equal-sweep double-bridge comparison already generally beat the learned policy. Retain individual examples of useful motion; cut a robust solver advantage.

## Reproduction and scope

See PLAN.md for sequential registration before each test. Code, complete distributions and raw action sequences are in this directory. All runs used local Apple arm64 CPU, Python 3, NumPy 2.4.2 and SciPy 1.17.1. No training occurred. Base git 24101e29c635210cffa598e4675faab765a5cbcb with independent user work present. This observational track has no Lean actor, verifier, policy updates, or training rollout budget. Preflight identified missing upstream Lean-stack dependencies on the Mac; the frozen CPU audits use only the archived arrays and independent solvers. External TSPLIB raw sources [pr76](https://raw.githubusercontent.com/mastqe/tsplib/master/pr76.tsp) and [kroA100](https://raw.githubusercontent.com/mastqe/tsplib/master/kroA100.tsp) and all DIMACS payloads are included and hashed. Prior model/source attribution and seed selection are in the [original report](../../standard_discovery_20261203/combinatorial/RESULTS.md). No selections here were used for training.

From this directory run:

```sh
c++ -O3 -std=c++17 descent.cpp -o /tmp/tsp-descent
python3 audit.py /tmp/tsp-descent
python3 continuation.py /tmp/tsp-descent
python3 recoding.py
c++ -O3 -std=c++17 three.cpp -o /tmp/tsp-three
python3 three_check.py /tmp/tsp-three
python3 triples.py
python3 dissect.py
python3 mis.py
python3 neutral.py
python3 release.py
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 hamming.py
python3 code_seam.py
python3 affine.py
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 scaled_codes.py
```
