# A one-clause SAT repair can begin outside the broken clause

We enumerated all 1,048,576 assignments on each of 32 original SATLIB uf20-91 formulas. For every assignment with exactly one false clause, we asked if *any* solution can be reached without exceeding a given number of false clauses. A focused move flips one of the variables of a currently false clause. The unrestricted graph allows any variable. Every endpoint is an actual satisfying assignment. [Official benchmark](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/RND3SAT/descr.html)

| Panel | One-false assignments | Cap | Reachable unrestricted | Reachable focused | Difference |
|---|---:|---:|---:|---:|---:|
| Discovery, 12 formulas | 1,627 | 1 | 1,473 | 1,366 | 107 |
| Fresh, 20 formulas | 2,007 | 1 | 1,717 | 1,130 | **587** |
| Fresh | 2,007 | 2 | 1,999 | 1,751 | 248 |
| Fresh | 2,007 | 3 | 2,007 | 2,000 | 7 |
| Fresh | 2,007 | 4 | 2,007 | 2,007 | 0 |

18 of 20 fresh formulas contain at least one cap-one separation. Counts pool related assignments; the formula is the independent unit. Fresh formula indices were fixed in advance. A solver may always choose a focused path moving toward a satisfying assignment in Hamming distance: any false clause contains a variable on which that solution differs. Bounding *temporary violations* changes reachability.

**Trace.** Assignment 13965 of uf20-01 violates only clause 7. Flip variable 20, leaving clause 7 false. Flips 17, 15, and 11 move the lone violation to clauses 68, 21 and 11 respectively. Flip 3 satisfies the formula. Exhaustive directed reachability shows every focused-only route from the original assignment has to break at least two clauses at once. The preparatory flip changes which later repairs are possible while the observable error stays identical. Bit zero of the assignment integer denotes variable 1. [Exact paths and counts](panel_1_12.json)

**Does this buy a solver?** On each of the 18 fresh formulas admitting the separation, we replayed a uniformly clause-focused minimum-break/random walker from the first witness, 128 seeds at 128 proposed flips each, charging rejected moves. At cap one, focused alone won 0/2,304; substituting a uniform variable on 10% of proposals won **879/2,304**. Removing the artificial cap gave **2,086/2,304** focused and **2,054/2,304** with the mixture. On one uniformly sampled one-false assignment on each same formula, uncapped results were 1,970 and 1,986. These are paired exploratory counts with clustered starts. No training. This is our described focused walk, not an upstream probSAT timing benchmark.

**Decision.** Retain the exact witness family as a diagnostic for policies that avoid temporary loss. Cut the proposal that a blanket increase in move freedom improves an ordinary competent SAT solver. The practical value would hinge on detecting when a learned solver itself imposes an effective barrier. [Fresh graph counts](panel_13_32.json) · [Walks including per-cell examples](walks.json.gz)

## Reproduction

Base 24101e2, exploratory additions in a dirty checkout. All runs local ARM64 CPU. Fetch the [SATLIB archive](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/RND3SAT/uf20-91.tar.gz). SHA-256 be2835295e8500bb28f0314eba70bd0deaff1250b187260f7b6d0772bdf111a5. Run in this directory:

```sh
c++ -std=c++17 -O3 barriers.cpp -o /tmp/standard-followup-barriers
python3 panel.py /tmp/standard-followup-uf20.tgz /tmp/standard-followup-barriers 1 12
python3 panel.py /tmp/standard-followup-uf20.tgz /tmp/standard-followup-barriers 13 32
python3 walks.py /tmp/standard-followup-uf20.tgz
```

Graph search starts at every satisfying assignment and traverses reversed edges within the cap. To reverse a focused edge the flipped bit must be the unique true literal of some clause in the successor. Thus visits exhaust the directed reachable set for every starting assignment at once. The random-walk replay independently reconstructs the false clauses of each saved cap-one witness directly from its DIMACS literals. Registered controls, raw numerical assignments, source hashes and timing are in [the plan](PLAN.md) and the two panel files.

## Independent forward check

A second implementation searched forward using literal tuples and independently enumerated solutions by backtracking. All 18 fresh selected witnesses admit a cap-one unrestricted path of exactly the Hamming distance to a nearest solution. On uf20-020, at least four preparatory flips are required along *any* cap-one path. On uf20-032 the same solution is reached by 7,19 at cap one, or 19,7 at cap three with focused moves; at cap two the shortest focused route costs ten flips. [Independent audit](independent_report.md)
