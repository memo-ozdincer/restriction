# Paper 1B handoff

## Independent AlphaBound verification of JIT routing boundaries

A separate implementation computed normalized suffix-vector closure and independently verified every Bellman transition in a dense evaluator.

- All connected unlabeled graphs through four vertices: only the paw fails (at four vertices).
- C5: closure of 598 normalized suffix vectors.
- C6: four-gate witness, 3 unrestricted versus 4 JIT swaps.
- P5: reproduced 3 versus 4 swaps.
- Failure paths independently checked by 0–1 BFS; search in breadth-first order certifies minimum interaction count for each reported failing graph.

Paw witness: physical edges 01,02,12,23; initial token layout [0,3,1,2]; requested interactions 02,01,12,02,01; OPT2, JIT3.

[Source report](https://github.com/memo-ozdincer/restriction/blob/7f0b2447/research/experiments/alphabound_residual_20261205/RESULTS.md) · [Raw closure data](https://github.com/memo-ozdincer/restriction/blob/7f0b2447/research/experiments/alphabound_residual_20261205/routing.jsonl) · [Independent audit](https://github.com/memo-ozdincer/restriction/blob/7f0b2447/research/experiments/alphabound_residual_20261205/routing-audit.jsonl).

## Exact linear-time star routing evaluator

For a star, only the center token c determines which requested pair can execute. An optimal suffix cost has form k+[c∉S], initialized k=0,S=all tokens. Prepending a request G={a,b} gives:

- If S∩G is nonempty: replace S by S∩G.
- Otherwise increment k and replace S by G.

This proves JIT optimality on every star width by induction and yields an exact linear-time evaluator (including initial-center charge). Four- and five-star closure counts11 and16. The uniform-metric service-system interpretation is documented in the same primary report.

This is a complementary constructive algorithm for a subfamily of the universal classification, with independent numerical corroboration.

## Complete ten-vertex pentagon join verification

AlphaBound independently checked **all 18,144 automorphism-orbit representatives**, equivalent to all 3,628,800 labeled layouts, of C5∨C5. All 141,120 violated target-edge queries admit a geodesic resolving swap. The separate seven-vertex support checker also reproduces the paw, claw and path case lists byte for byte.

[Full join results](https://github.com/memo-ozdincer/restriction/blob/441e6a40/research/experiments/alphabound_papers_20261205/RESULTS.md) · [Join verification implementation](https://github.com/memo-ozdincer/restriction/blob/441e6a40/research/experiments/alphabound_papers_20261205/join10.py) · [Raw certificate](https://github.com/memo-ozdincer/restriction/blob/441e6a40/research/experiments/alphabound_papers_20261205/join10.json).

## Full existing routing evidence

[Writer handoff](https://github.com/memo-ozdincer/restriction/blob/21e03b13/research/manuscripts/paper1_quantum_handoff/README.md) · [Scope and theorem statements](https://github.com/memo-ozdincer/restriction/blob/21e03b13/research/manuscripts/paper1_quantum_handoff/SCOPE_LOCK_1B.md).
