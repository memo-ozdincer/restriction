# Can finishing reveal better SAT assignments?

On 56 fresh SATLIB formulas the best allocation of an 8,192-flip budget among the four registered choices was **two raw-ranked starts**, which solved 29. A single long run solved 25 and eight short runs solved 19. Fresh continuations changed the interpretation of the short-run winners. On 13 formulas a strictly worse starting assignment yielded a solution that every raw-minimum start missed within 1,024 flips. When we restarted the very same assignments with fresh randomness, the previously winning assignments solved less often on nine of those formulas.

## Experiment

Formulas 45–100 of the public uf250-1065 collection each contain 250 variables and 1,065 ternary clauses. We restored the published NLocalSAT TensorFlow graph and weights, decoded its prediction, then drew eight complete assignments with the authors' nine-percent per-variable perturbation rule. The downstream finisher uses the standard SC13 probSAT flip rule throughout. This tests neural initialization followed by ordinary search. The upstream solver's optional learned guidance plays no role. Source ranking uses only the number of initially violated clauses. Every arm receives the same proposals and returns the best assignment visited. All primary seeds, allocations, and the stochastic replay test appear in [the plan](PLAN.md). [NLocalSAT source and weights](https://github.com/myxxxsquared/NLocalSAT/tree/40da263a93551bbf4f828bba9032cb389d3209fa) · [SATLIB benchmark](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/RND3SAT/uf250-1065.tar.gz)

| Raw-ranked learned starts | Solved at 2,048 flips | Solved at 8,192 | Mean violated clauses at 8,192 | Actual flips at 8,192 | Solved at 32,768 |
|---|---:|---:|---:|---:|---:|
| 1 | 11 | 25 | 0.750 | 316,387 | 44 |
| 2 | 9 | 29 | 0.589 | 311,794 | 46 |
| 4 | 5 | 20 | 0.768 | 348,524 | 36 |
| 8 | 4 | 19 | 0.929 | 363,218 | 40 |

Each column's budget is per formula, divided equally among its starts. A satisfying assignment stops the search. Each flip scores the three candidate variables in a broken clause. Maintenance work per flip can vary. Ranking and the shared neural forward pass are additional common costs. Alone, the top raw start solved just six when limited to 1,024 flips. Giving the eight starts eight times that work makes more short-run successes easy to misinterpret.

## How much of a rank reversal survives fresh flips?

At 1,024 flips on 38/56 formulas, a strictly worse raw start beat every tied raw minimum in terminal best cost. On 13, the improvement reached zero. For each of the 13, we froze the earliest such successful assignment and one deterministic raw minimum. We ran each pair with 64 new common continuation seeds. Previously winning assignments solved 97/832 runs, the raw minima 131/832. In paired replays, 73 successes were unique to the previously winning assignment and 107 to the raw minimum. Four formulas favored the former and nine favored the latter. Replays share formulas and assignments.

On formula 89 a start with 59 broken clauses solved in 604 flips. Its raw-minimum rival with 27 broken clauses needed 1,032 flips, just eight beyond the original cutoff. Under fresh seeds the same two starts solved 12/64 and 28/64. Formula 87 went the other way, 10/64 and 2/64. A single lucky run identifies a useful realized trajectory, while repeated continuations measure the quality of the starting assignment itself.

## Controls and scope

- At 8,192 flips, raw-ranked uniform starts solved 29, 25, 16 and 3 cases using one, two, four and eight starts respectively. A single unranked uniform start solved 22. An independently compiled unmodified probSAT reproduced every unranked first run's success and flip count.
- With learned starts, the first two unranked perturbed proposals solved 24 at 4,096 flips apiece. The single unperturbed neural prediction had fewer broken clauses on average (17.9 vs. 48.1 after perturbation and 133.5 for uniform), yet solved 19 with one long run and 21 with two independent 4,096-flip runs from the identical predicted vector.
- CaDiCaL 1.9.5 solved 56/56 in roughly 33 aggregate local CPU wall seconds. Each certificate was checked against the original clauses. CDCL conflicts and stochastic flips have different costs.
- One public satisfiable random 3-SAT family, one neural checkpoint, one proposal bank per formula. There is no training, hardness-generalization claim or evidence that this policy beats a competitive SAT solver.

## Replay

The benchmark archive SHA-256 is `ebe9b90d674bfd4d3cc76ed048f144e2728b1758cb8aac157c7ce38bb1d1931d`. Use probSAT revision `d5e1d4c80fdcc89ff5db3b5e4afebd303bf78fa6`. The builder verifies the source digest. Extract NLocalSAT's pretrained-model.7z and use the debug-168000 checkpoint prefix. The run used a local C compiler, Python 3.12, TensorFlow 2.22 in v1 graph mode, NumPy and python-sat. The raw records include exact checkpoint and per-formula hashes, seeds, host, checkout, software versions, full assignments and timings. The independent verifier scores them directly from DIMACS.

From this directory, create /tmp/rrl-selection-nlsat and run the following with the appropriate paths.

```sh
python build.py /path/to/probSAT.c
python run.py /path/to/extracted/cnfs /path/to/pretrained-model/debug-168000
python audit.py /path/to/extracted/cnfs
python confirm.py /path/to/extracted/cnfs
python controls.py /path/to/extracted/cnfs /path/to/probSAT.c
```

[Raw records](records.json.gz) · [Independent allocation audit](audit.json) · [Fresh-seed witnesses](confirmation.json.gz) · [Control outputs](controls.json.gz)
