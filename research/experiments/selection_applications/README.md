# What survives when the circuit is larger than the pretrained model?

The frozen AlphaCNOT policy accepts an eight-wire residual. On public 16–64-wire linear transforms the gate count depends strongly on how the classical solver chooses those eight wires. The strongest deployable selection result concerns cost: for a search that solves fifty layouts and compiles its eight raw-shortest circuits, we can recover the exact same eight using an admissible stopping rule.

## A faithful early exit

First compute the outer gate cost of every layout. For the residual matrix M, count the nonidentity rows and nonidentity columns. Each mismatching row must be targeted at least once in a row-addition reduction. Transposing and reversing a circuit gives an equal-length reduction of its transpose, so the column count is also a lower bound. Rank(M−I) gives another bound because a CNOT changes a matrix by rank at most one (in fact it is already bounded by each count). Add the maximum of these three to the outer cost. Process the layouts in increasing order of this bound, using original layout index to break ties. Stop when the next lower-bound/index pair cannot beat the eighth-best solved raw-length/index pair. The remaining circuits cannot displace any finalist. The argument holds for the fixed outer draft with the frozen residual solver; compiling every draft before ranking would change the objective.

Two live searches separately executed on three untouched 64-wire maps gave byte-identical compiled gate sequences for all 24 finalist slots. Early exit ran in batches of four. Counts below include failed proposals. Policy steps count logical model decisions, including shared states that may be memoized within a batch.

| Public 64-wire map | Full / early layouts | Full / early policy steps | Final CNOTs in both | Full / early wall seconds |
|---|---:|---:|---:|---:|
| FSE_SKOP15_8x8_8 | 50 / 20 | 1,111 / 493 | 1,240 | 0.91 / 0.81 |
| FSE_SKOP15_i_8x8_8 | 50 / 28 | 1,016 / 542 | 1,195 | 0.93 / 0.76 |
| Fox_Mu8 | 50 / 16 | 1,167 / 384 | 1,420 | 0.75 / 0.71 |

This saves 56.9% of policy steps across these three files. The single-machine wall timings include preparation, model inference, verification and compilation, exclude model and compiler startup, and run the full arm first. The supplied inverse is a related function. The archive replay recovered the exact original finalist indices in all 128 matrix/pivot records, comprising two orderings of the same 64 labeled targets. The savings varied:

| Archived collection | Matrices | Full logical steps | Early, outer-only lower bound | Early, including residual lower bound |
|---|---:|---:|---:|---:|
| Fixed pivots, widths 16–32 | 61 | 45,303 | 30,561 | 22,830 |
| Adaptive pivots, widths 16–32 | 61 | 58,568 | 50,140 | 43,844 |
| Fixed pivots, width 64 | 3 | 2,494 | 897 | 714 |
| Adaptive pivots, width 64 | 3 | 3,162 | 1,353 | 1,200 |

## What actually shortened the circuits

Every named public binary diffusion matrix at widths 16 and 32 in the pinned collection was included, plus nine analytical and coding targets. For each layout, the original wrapper pays for elementary operations to isolate predetermined wires. Changing the pivot to the remaining wire with lowest immediate isolation cost leaves the residual model, gate alphabet, budget and verification unchanged. Screening uses only the known outer costs to pick eight of fifty layouts, before running the model. Smaller is better.

| Public width | Labels (distinct matrices) | Fixed first eight | Fixed screen eight | Adaptive first eight | Adaptive screen eight | Adaptive raw top eight of fifty | Adaptive screen, PMH residual | Full-width PMH raw top eight of fifty |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 16 | 23 (21) | 66.61 | 62.52 | 57.61 | 55.26 | 54.65 | 56.30 | 89.26 |
| 32 | 29 (28) | 302.93 | 290.86 | 228.14 | 221.76 | 221.76 | 222.76 | 544.97 |

After removing duplicate target matrices, fixed-to-adaptive screening improved 46/49, tied two and lost one. Mean gates on distinct 16-wire matrices went from 63.24 to 56.00, and on distinct 32-wire matrices from 294.07 to 223.86. On three preregistered 64-wire matrices the change was 1,614→1,188, 1,660→1,275 and 1,588→1,227. A matched classical PMH residual gave 1,192, 1,275 and 1,227. Most of this improvement is classical. A separate arbitrary row-or-column Hamming-descent baseline with the first eight layouts averaged 61.70 and 262.69 on the 16- and 32-wire published labels. On extended Golay it produced 70 gates versus adaptive screening's 80. The 32-wire prefix construction went from 50 to the canonical 31, and the polar transform from 138 to 82 against a canonical 80.

## Where stronger published circuits win

We found 19 supplied author circuits on 16 labeled targets; equivalent terminal output permutations were recovered exactly. Fixed-output comparisons charge the full three CNOTs per swap whenever conversion is required. The native gate counts below preserve the author's port convention. Direct local rewriting on the original 19 gate lists and nine analytical constructions improved neither size nor depth, in forward or reverse traversal. The author AES construction uses 107 CNOTs versus our 153. Our gate counts beat the shorter supplied native construction on two targets. The trade-off is large: 204 gates and depth 59 versus 226 and depth 18 on C_BeiKraLea16_4x4_8; 192 and depth 74 versus 207 and depth 17 on FSE_LiuSim16_4x4_8. These are depth-oriented artifacts and this is no claim of a literature record. No physical routing or ancillae were used.

## Reproduction and evidence

The staged hypotheses and tie rules are in [PLAN.md](PLAN.md). The 50-layout bank is generated with seed 728039 + width. The author eight-wire identity-mix model and five-wire compiler setup are inherited from [the parent implementation](../selection_scale/run.py). Run with NumPy, JAX and Qiskit 2.6.2; install the input snapshots at the two paths defined at the top of suite.py. Source checkouts are [the diffusion matrix bank](https://github.com/rub-hgi/shorter_linear_slps_for_mds_matrices/tree/1de21b4ea01676c1bb8fb6632a7358884911e952) and [the author circuit artifacts](https://github.com/DerryAlex/circulant_synth/tree/73ff05008ae1d9445a69bc792653726cdccdca5b).

From this directory run run.py with fixed and dynamic, each with and without --64, then run classical.py, references.py, lazy.py --archive and lazy.py. The gzipped files contain complete matrices, source checksums, raw and selected compiled circuits, solver steps, indices, timings and exact comparisons; the reduction sequence encodes a CNOT as control × width + target. Fixed and dynamic files use reduction order. Reverse to execute the forward map from the identity. Local Mac CPU execution from repository baseline 622a4dfd with this new experiment uncommitted. No models were trained, no cluster job remains outstanding, and no solver optimality is implied.

## Addendum — do the two certificates compose?

The [missing-control argument](../selection_safe_prune/README.md) can tighten each eight-wire residual estimate before solving the layout. Insert that bound in the same selector, keeping layout generation, pivot order, ties, batching and the five-wire compiler fixed. On the three previously evaluated 64-wire cases, both selectors were rerun. Each returned all eight exact compiled finalist sequences produced by the exhaustive arm.

| 64-wire map | Changed-row/column → missing-control layouts | Logical policy steps | Final gate count |
|---|---:|---:|---:|
| FSE_SKOP15_8x8_8 | 20 → 16 | 493 → 385 | 1,240 |
| FSE_SKOP15_i_8x8_8 | 28 → 16 | 542 → 318 | 1,195 |
| Fox_Mu8 | 16 → 16 | 384 → 384 | 1,420 |

Across these three related cases, 1,419 → 1,087 is a further **23.4% reduction** in logical decisions, or **67.0% fewer** than the 3,294 required across all 150 candidate layouts. Batches of four cause stepwise changes in work. On the full archive, using serial stopping as before, the same upgrade saved 7,758 of 68,588 decisions (11.3%) and 426 of 3,637 layouts. All 128 target/order records retained exactly the historical eight finalists. There were 85 strict reductions in policy steps and 43 ties.

| Archive | Records | Old / strengthened policy steps | Old / strengthened layouts |
|---|---:|---:|---:|
| Fixed order, 16–32 | 61 | 22,830 / 19,274 | 1,358 / 1,143 |
| Adaptive order, 16–32 | 61 | 43,844 / 39,844 | 2,194 / 1,992 |
| Fixed order, 64 | 3 | 714 / 649 | 33 / 30 |
| Adaptive order, 64 | 3 | 1,200 / 1,063 | 52 / 46 |

The individual live runs took 0.59–0.81 seconds with the old bound and 0.56–0.70 seconds with the stronger bound on this CPU. This single ordered run supports a claim about deterministic policy decisions; throughput at another batch size or hardware remains open. Run crossover.py after generating the baseline files. crossover.json.gz records queried layouts, oracle finalist identities, logical decisions, live circuits and elapsed times. The registration precedes the comparison in PLAN.md.
