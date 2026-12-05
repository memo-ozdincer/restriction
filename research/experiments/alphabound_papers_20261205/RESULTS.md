# Paper 1A and 1B evidence

**Decision.** Retain the optimized two-write certificate in the experimental six-wire solver. Treat the line quotient as a stronger lower bound with a measured fresh-instance runtime cost. Publish the star evaluator and full ten-wire join check with the standalone routing classification. The constant-weight code shell remains a secondary result.

## Exact CNOT results

The two-surplus relaxation is proved in [HISTORIES.md](HISTORIES.md). Together with pairing it certifies **6,129,653/9,999,360** exact GL5 distances. It adds 1,189,900 beyond pairing, including 966,760 inside the original one-move residual. Pairing and two-surplus together close 2,167,580/2,258,310 of the original lookahead gain, leaving 90,730, and close 284,180 beyond that backup. GL4 gains another 1,764 beyond pairing, reaching 19,595/20,160. These are complete deterministic BFS populations.

Z3 4.13.3 found no unlisted surplus-count shape and independently verified shortest lengths for the actual lookahead witness [10,1,13,8,16] and prior counterexample [13,14,7,11,19]. These two bounded SMT cases do not establish arbitrary-width soundness alone. The proof uses the finite partition of extra writes and the actual control required at every host write. A reasoning model proposed the structural formulation in this research session; there was no autonomous, blinded or budget-matched model comparison.

All six-wire arms verified every one of the same 773 circuits, with the same output digest. Pairing / general two-write / frontier-only lookahead used 389,487 / 265,875 / 290,809 nodes. The original two-write implementation and frontier-only policy both lost on native time. The factored implementation and per-draft cache retained the 265,875 nodes. Comparing to pairing in forward / reverse order, wall times were 69.87 vs 74.15 ms / 69.67 vs 71.65 ms and native times were 46.97 vs 50.68 ms / 47.02 vs 49.82 ms. The first row of each timing file is warmup. These short timing measurements apply to the recorded workload and host. Exhaustive equivalence of the factored and reference predicates at r+2 was checked for every GL4 and GL5 matrix.

## Exact path crossings

A fixed-target all-bipartition integer cover using log operator Schmidt ranks collapses to the prefix rank sum on a path. The commutator proof and scope are in [CUT_COVER.md](CUT_COVER.md). All 149,990,400 GL5 bipartition checks passed. The exact line census is 10,397 tight for rank alone, 18,032 for max(rank, BFJ, F29), and 51,802 after replacing rank with exact crossing costs. The subtraction yielding +33,770 uses the combined comparator.

The five- through eight-wire IDA* experiment uses independently verified optimal lengths on twelve fresh constructions per width and a disjoint second panel of twelve. The strengthened rank-cache comparison was preregistered after the first replay suggested that caching explained its speedup. Baseline and quotient have identical target sets, gate order and all-to-all controls. The following are means over the two arm orders in line-cache.jsonl. Cold time charges setup once per panel. The disjoint column uses the retained cut cache and a new whole-matrix bound cache.

| Width | Cold nodes, rank / quotient | Cold ms, rank / quotient | Disjoint nodes, rank / quotient | Disjoint ms, rank / quotient |
|---|---:|---:|---:|---:|
| 5 | 429 / 386 | 7.3 / 9.4 | 724 / 694 | 8.6 / 10.7 |
| 6 | 1,562 / 1,508 | 21.4 / 39.7 | 1,129 / 1,019 | 19.9 / 24.5 |
| 7 | 6,687 / 6,466 | 50.2 / 77.8 | 4,823 / 4,735 | 42.5 / 67.7 |
| 8 | 14,697 / 14,554 | 78.3 / 145.6 | 7,685 / 7,685 | 88.9 / 170.1 |

Exact crossings were faster on repeated identical targets after filling their caches. The disjoint panel and cold panel were slower at every width in both timing orders. The on-demand quotient implementation supports eight wires without treating any projected or truncated cost as exact. Reported search nodes count IDA* visits, while wall includes all quotient work. No independent speed advantage for hard or dense path instances was demonstrated.

## Routing

All 18,144 automorphism-orbit representatives of the ten-vertex pentagon join passed, equivalent to all 3,628,800 labeled layouts. All 141,120 violated target interactions admitted a geodesic resolving swap. A separate seven-vertex support checker reproduced the pinned paw, claw and path case lists byte for byte. The global-to-local justification keeps the four motif vertices, at most one additional first-swap vertex, and at most two second-swap vertices. The source manuscript includes the detailed converse, the two positive base-case tables, the all-size star recurrence and quadratic recognition. The complete finite computation supplements the arbitrary-size proof.

## Replay and inventory

Starting revision 658f6a58, clean before registration. Local CPU experiments were conducted in the AlphaBound worktree. The independent routing proofs are from quantum commits 437600af and b4875779. Preflight lacked cluster-only Ray/CUDA/Lean dependencies. No cluster jobs, model training, verifier changes or dataset downloads were needed. The bounded SMT runtime installed z3-solver 4.13.3.0 in an isolated uv environment. All raw counters, target rows, shortest lengths, proofs, generated manuscripts and provenance are tracked. IDA* order is deterministic; line PRNG seeds are 51108 plus width. Shell exit, hardware, version and file checksums are provided by the replayable commands, environment record and manifests.

From this directory:
- Compile census.cpp with C++17 and -O3; add -DAUDIT_FACTORED to verify predicate equivalence as well. Stdout and stderr are both experimental outputs.
- Run `uv run --no-project --with z3-solver==4.13.3.0 python soundness.py`; run repair_new.py with and without --factored after the proof checks.
- Compile rank_cover.cpp with C++17 and -O3. Run line.py with and without --cache-test.
- Run join10.py. For the separate support replay, extract research/experiments/quantum_jit_characterization_20261205/proof_audit/check.py from 437600af, run it in a temporary directory and compare its results.json to the pinned file at the same commit. support-check.txt includes the exact SHA-256.
- Run the math manuscripts' render.sh to regenerate both PDFs. Paper 1B consolidates the positive theorem and converse in the pinned quantum branch, its human proof and base-case supplements, and the new star and exhaustive-join sections. The October 2 thesis date is taken from the bibliographic repository. No manuscript was submitted externally.
