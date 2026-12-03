# A blind departure at probSAT's final clause

We modified the published probSAT SC13 solver at one action. Starting from its normal random assignment, we waited for its first state with one unsatisfied clause and no immediate satisfying flip. At that point the blind policies chose one variable uniformly from all 250 or uniformly among the variables whose flip leaves every clause's status exactly unchanged. The two-flip control looked for a neutral move that opens a satisfying flip of a variable in the broken clause. Each arm then returned to native probSAT, including the second flip of the lookahead control. No limit was imposed on the number of temporarily unsatisfied clauses. Each attempt had 10,000 flips. The other changes record assignments and move choices and batch independent native seeds. [Registered hypotheses](PLAN.md) · [Authors' implementation](https://github.com/adrianopolus/probSAT/tree/d5e1d4c80fdcc89ff5db3b5e4afebd303bf78fa6) · [SATLIB](https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html)

| Stage and endpoint | Ordinary | Uniform global | Uniform neutral | Two-flip lookahead |
| --- | ---: | ---: | ---: | ---: |
| Discovery, finish within 64 flips of trigger | 38/308 | 32/308 | 27/308 | 37/308 |
| Discovery, solve from random assignment | 176/384 | 175/384 | 172/384 | 176/384 |
| Held-out, finish within 64 flips of trigger | 83/782 | 85/782 | 83/782 | 82/782 |
| Held-out, solve from random assignment | 436/1,024 | 431/1,024 | 432/1,024 | 436/1,024 |

The policy selection rule on 12 discovery formulas selected ordinary. On 32 held-out formulas global gained 31 and lost 36 paired finishes, and neutral gained 70 and lost 74. The largest number of distinct trajectories came from the neutral moves, but performance on these formulas gives no reason to adopt the intervention. Discrepancies across paired solver seeds are descriptive. Seeds within a formula share the same instance.

**Why a two-flip shortcut did little.** Sixteen held-out trigger states contained a two-flip solution. Every one admitted an initially neutral flip followed by a focused flip. Plain probSAT solved all sixteen in two to twelve moves. For example, on uf250-039, seed 703903, the two methods reached the exact same solution in two flips: native 78 then 54, lookahead 54 then 78. In any such path y then x, x belongs to the original broken clause. After x alone, y is one move from a solution. Every remaining broken clause must therefore contain y, and flipping y breaks zero clauses. Even with the least favorable possible second-clause selection, the idealized native distribution had at least 23.3% two-step success probability in each of the sixteen states. This is an order-of-moves explanation established on actual native trajectories. The probability bounds use normalized floating weights and ignore discretization of libc rand. [All held-out pairs and bounds](heldout-pairs.json)

**Verification.** An independent bit-plane DIMACS evaluator rechecked all 5,632 terminal assignments (including the number of broken clauses in failures), reconstructed neutral sets, and enumerated every two-flip finish at every qualifying ordinary checkpoint. Every bounded post-intervention trace ending within 64 flips reproduced its exact assignment. For the first seed on each of all 44 formulas, the unmodified upstream binary matched status and flip count, and exactly matched its successful assignments. The recorded counterfactual stem and native chosen variable agree across all four arms at every seed. Archived data include every fork and final assignment, the first 64 post-fork moves, hashes, and per-formula contrasts. The archives omit pre-trigger and longer-tail move sequences, which can be regenerated with the same C library. No speed comparison between arms was attempted because shared diagnostic instrumentation enumerated the extra alternatives. Solver flips and candidate checks are in the raw files. [Fresh raw](heldout.jsonl.gz) · [Fresh counts](heldout-summary.json) · [Discovery raw](discovery.jsonl.gz)

**Reproduction.** Base 8bc2eed2 in a concurrently modified checkout. Local Apple arm64 CPU, four workers, Apple libc rand, starting seeds 700000+100×formula ID through +31. The four conditions together took 0.95 s for discovery and 2.18 s for held-out generation, excluding verification and setup. No accelerator or learned weights. From the directory run the following with the uf250 archive extracted under /tmp/dep-native-cnfs. Data archive [uf250-1065.tar.gz](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/RND3SAT/uf250-1065.tar.gz), SHA-256 ebe9b90d674bfd4d3cc76ed048f144e2728b1758cb8aac157c7ce38bb1d1931d; upstream probSAT.c SHA-256 ef6e1e562e5fee823079c495a2867d4baf763ed2cad79e2a2ed959af77399681.

```sh
python3 instrument.py /tmp/dep-native-probsat/probSAT.c /tmp/departure_native.c
cc -O3 /tmp/departure_native.c -lm -o /tmp/departure_native
cc -O3 /tmp/dep-native-probsat/probSAT.c -lm -o /tmp/departure_original
python3 panel.py /tmp/dep-native-cnfs /tmp/departure_native discovery
python3 analysis.py discovery
python3 panel.py /tmp/dep-native-cnfs /tmp/departure_native heldout
python3 analysis.py heldout
python3 verify.py /tmp/dep-native-cnfs /tmp/departure_original
```
