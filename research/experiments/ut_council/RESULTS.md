# Council: looped attention results (2026-12-02)

## Executive finding

The previous learned-execution successes do **not** automatically transfer to unconstrained global attention. Two separable limits reappear: acquiring the native composition rule, and learning which already-mastered computation to invoke next. Noise sometimes preserves and extends acquired local behavior; it does not unlock a general interpreter. A static memory/query architecture makes a large difference. Randomized horizons stabilize even wrong answers. The tests are small, exact, synthetic, and are not published benchmark reproductions or priority claims.

## Paper-relevant discriminators

[Original Universal Transformer](https://arxiv.org/abs/1807.03819) already demonstrates algorithmic tasks and recurrent attention; [Loop, Think, & Generalize](https://arxiv.org/abs/2604.07822) studies systematic composition, depth extrapolation and shortcut rejection; [Zhou et al.](https://arxiv.org/abs/2610.19768) already separates retention and reuse with in-context Mealy machine supervision and interventions. [STARS](https://arxiv.org/abs/2605.26733) studies fixed-point stabilization through Jacobian penalties and random depth. We target the narrower terminal-reward competent-fork question and failure of self-directed execution, not novelty of loop recurrence or generic stability.

## A. No supplied parsing graph

[Raw-prefix pilot](../ut_serialized_pilot/RESULTS.md): 16 endpoints (two seeds each terminal RL / terminal-label CE prefixes, four matched RL suffixes). Both CE bases solve all 18 primitive entries but only 42/64 and 29/64 four-leaf expressions. All four forks fail qualification. Deep accuracy around chance, at most 2/64 same-token-multiset changed-label pairs both correct. No basis for claiming noise has failed to improve a competent parser, because such a parser was not acquired.

[Syntax discriminator](../ut_serialized_syntax/RESULTS.md): six CE prefixes after short staged curriculum. Raw / inert marker / closing marker at four leaves 85/128, 71/128, 84/128; closing vs inert is length/cost matched and improves native accuracy moderately but fails qualification; all solve primitive pairs, none reliably compose. No conditional RL suffixes launched. OOD16 chance. Do not scale this unchanged configuration.

## B. Already mastered noncommuting commands

[Global looped composition](../ut_reuse_pilot/RESULTS.md): 2,421 parameters; 0/4 terminal-RL prefixes qualify; 3/4 terminal-label CE prefixes qualify. Their exact paired RL suffixes produce:

| Endpoint | Frozen | Ordinary RL | Gaussian RL | Random horizons | Both |
|---|---:|---:|---:|---:|---:|
| Native1–4 exact probability | 98.92 | 90.44 | 97.85 | 83.59 | 89.35 |
| Length6 at12 ticks | 44.81 | 49.31 | 58.60 | 58.50 | 60.81 |
| Length8 at16 ticks | 38.16 | 40.23 | 50.15 | 47.42 | 48.40 |
| Length16 at32 ticks | 34.69 | 37.74 | 34.13 | 34.67 | 32.59 |
| Length32 at64 ticks | 34.85 | 34.15 | 36.16 | 33.11 | 34.11 |
| Length32 correct at64 then wrong at128 (count) | 28/101 | 26/98 | 29/104 | 2/98 | 0/97 |

Randomized loop counts greatly improve the measured retention, not correctness. Independent external scheduling diagnostic: 32-command direct execution frozen97/288, ordinary104/288, noisy96/288; same weights called on successive four-command chunks with predicted (not oracle) intermediate values frozen252/288, ordinary148/288, noisy229/288. One-/two-command chunks 288/288 on frozen, ordinary and noise. This directly exposes competent local computations that are not self-orchestrated. The schedule is supplied in the diagnostic, so it is **not** an unassisted success, nor evidence of discovering a general interpreter.

## C. Learned attention routing

[Random in-context permutation pointer pilot](../ut_frontier_pilot/RESULTS.md): 10,224 parameters. No supplied attention matching edges or path; task supplies key/successor fields and loop count equal to hops. A full recurrent memory architecture fails qualification under both RL and terminal CE (6 prefixes). Static read-only records + recurrent query: all three CE prefixes qualify, all three ordinary RL prefixes fail. Exact paired suffixes, frozen inference. On held-out 16-key single-cycle banks (training 8 keys, 1–4 hops):

| Endpoint | Frozen CE | Ordinary RL | Noise RL | Ordinary CE | Noise CE |
|---|---:|---:|---:|---:|---:|
| 11-hop | 74.74 | 50.13 | 72.66 | 65.62 | 88.67 |
| 15-hop | 30.86 | 22.92 | 42.71 | 17.58 | 55.21 |
| Every one of 15 intermediate steps | 27.34 | 19.01 | 39.58 | 13.67 | 52.47 |
| Rewired changed-answer pair both correct | 64.64 | 33.86 | 58.73 | 53.03 | 78.65 |

Noise RL preserves most of the competent baseline and improves 15-hop performance, but 11-hop and rewiring do not beat frozen. Noise CE improves more broadly. None reliably execute 31 hops. [Pure RL acquisition follow-up](../ut_frontier_pilot/acquisition/RESULTS.md): six additional paired static-memory runs (noise throughout or after first 800 single-hop updates), no qualifications; clean/noise/delayed native4 21.48/18.62/21.09%. Static clean RL still receives thousands of mixed groups per seed, so this is not merely an all-zero reward problem. No evidence that noise alone teaches a general routing algorithm from scratch.

## Council's next candidates (not claims of success)

1. Generic recurrent scratch/read affordance with no externally imposed execution order, for sequential commands where the chunk diagnostic establishes accessible local skill. Compare learned soft/hard attention and full global UT; do not give oracle next address, required increment or intermediate reward. Ordered records with input IDs can be physically shuffled. Counterfactual order sensitivity and native competence gates required.
2. In-context random operation tables, new semantics per episode, with changed-table-entry counterfactuals. Demonstrates learning an interpreter rather than memorizing a fixed algebra, conditional on native competence.
3. Vary number of independent programs processed in one looped memory; test query interference and recombination. Separate data/graph structure from execution schedule.
4. If reliable learned execution is obtained, assess parameter frontier and state-transplant causality; do not scale model size to obscure failure of primitive acquisition. Test actual hard tasks only after a precise new observation supports it.

The strongest general conclusion is a distinction between possessing a local computation and orchestrating its application. This suggests an architecture/training interface problem, not another fixed-point regularizer. Retention must be scored with correctness, and extrapolation must be compared with the original frozen policy, not just a degrading continuation.

## D. Free learned scratch-read schedule (follow-up completed)

[Scratch pilot](../ut_scratch_read_pilot/RESULTS.md), 2,358 parameters, job3000412. Generic scratch GRU and learned read cursor can read any memory address at every step; no prescribed serial order, increment, intermediate reward or label. All four ordinary terminal-RL prefixes (soft/hard read, two each) fail native qualification, as do two terminal-label CE soft-read fallbacks. Native expected 42–53%, chance-like long extrapolation. Hard paths visibly collapse to a fixed address or hop then stall, confirming read freedom but no useful learned schedule. No conditional suffixes launched. This is a failed acquisition intervention, not an assessment of noise after competent scratch acquisition. The original competent frozen model cannot be directly transplanted into this different controller, so the follow-up does not invalidate that local skill. Stop architecture-shopping and test published backbones (see PUBLISHED_PLAN.md).
