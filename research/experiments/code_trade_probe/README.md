# The 11th word of a binary code

On the binary length-ten, minimum-distance-four benchmark, **every possible tie choice under maximum compatible degree reaches an optimally extendible set at ten words and a set with no optimal extension at eleven**. A single random legal word at position seven gives the ordinary greedy search a **139/1980 (7.02%)** chance of constructing an optimal code of 40 words. Position seven was investigated after finding an oracle witness; the fraction averages over every legal move and all subsequent random greedy ties at that fixed prefix. This is a finite calibration result. The existing classical orbit solver already constructs an optimum cheaply. [Prior classical solver](../code_orbits/README.md) · [Hypotheses in launch order](PLAN.md)

## What happened to the near misses

The inputs are the four direct best-of-128 construction trajectories in [the original raw file](../code_orbits/raw.json). A Hamming-cube isometry permutes bit positions and complements any subset of positions. Every optimal (10,40,4) code is isometric to the saved optimal code by the [Litsyn–Vardy uniqueness theorem](https://research.ibm.com/publications/the-uniqueness-of-the-best-code). We exhaustively counted all 3,715,891,200 isometries per sequence. Counts of isometries include multiplicity from the 320 automorphisms of the optimum.

| Archived seed | Size | Most incumbent words in any optimum | Minimum deletions | Longest optimally extendible forward / reversed prefix |
|---|---:|---:|---:|---:|
| 0 | 36 | 22 | 14 | 10 / 9 |
| 1 | 36 | 22 | 14 | 10 / 7 |
| 2 | 36 | 22 | 14 | 10 / 7 |
| 3 | 36 | 24 | 12 | 10 / 9 |
| Truncated, translated optimum | 36 | 36 | 0 | 36 / 36 |

Each deletion count measures the difference between endpoint sets. The four final sets are pairwise inequivalent. At moves 10 and 11 the four unordered prefixes are mutually isometric. The full greedy tie census proves that all 8,026,324,992,000 possible ordered eleven-word histories fall into a single such class. At every stage there was a single unordered class, allowing exact multiplication of tie counts. We checked equivalence by matching the multiset of binary columns after translating an anchor word to zero. [All histories by size](greedy_census.json) · [Pairwise isometries](isometries.json) · [Endpoint witnesses](results.json)

At the observed seed-zero frontier the ten words belong to three different optimal completions. Among 295 legal next words, 71 preserve at least one of these completions. Exactly three attain maximum residual degree 270. All three destroy every optimum. The highest degree among viable words is 266. Choosing the original word 640 leaves just two inclusion-minimal incompatible subsets inside the 11 words. Their sizes are six and eight. The size-six obstruction consists of 958, 756, 903, 869, 808 and 640. Removing any one of these six makes the remaining five compatible with an optimum. This rules out a purely pairwise diagnosis for this prefix. [Exhaustive subset audit](branch_results.json) · [Independent column-multiset checker](forks.json)

## Which single decisions give the ordinary solver access?

We tested every possible location for a single departure from maximal degree, with oracle tie-breaking allowed everywhere. The search over subsets of the fixed optimum quotients by all 320 automorphisms. Every action's degree was scored against the entire remaining universe. Successful cases stop on the first verified witness. Failed cases exhaust their reachable sets. A single intervention can succeed at each of steps 4 through 11. Position 1 has only a tie; positions 2 and 3 cannot give a complete solution through one departure followed by greedy play. The furthest optimally compatible length is respectively 10, 10 and 11. For positions after 11 the first eleven greedy actions have already excluded every optimum. [Per-position witnesses](steps.json)

The first success deviated at step seven. From 3, 12, 48, 192, 768, 86 it picked 231 with 369 residual neighbors; the maximum was 394 and 107 of 440 legal actions ranked higher. On release with fresh random tie-breaking, 36 of 128 continuations reached 40. A fixed ordinary greedy seventh move, 533, reached 36 or 32 across all 128 matched tie seeds. Exact calculation gives **5/18** for the selected move. The first six words are isometric, as an unordered set, to every ordinary greedy six-word prefix. [First successful path](one.json) · [Released trajectories](release_seven.json) · [Exact probabilities](probabilities_7.json)

At the other extreme, step eleven's sole highest-degree viable action, 674, preserves an attainable optimum but reduces the terminal size under ordinary greedy on this panel. From 640 the solver reached 36 on 92 seeds and 32 on 36. From 674 it reached 35 on 83 and 33 on 45. Its exact probability of subsequently reaching 40 is zero. Of the 71 viable 11th moves only six give access to 40 under ordinary greedy; three yield probability 1/3 and three yield 247/2304. Uniform over all 295 legal moves yields **203/45312 (0.448%)**. [Released trajectories](release.json) · [All 71 exact probabilities](probabilities_11.json)

## Accounting for oracle selection

For each legal move at step seven we enumerated all compatible optima from the 144 containing the six-word prefix and every viable random greedy continuation by subset dynamic programming. The DP divides by the number of *all* maximally greedy choices, including those that destroy the target. Completed codes are disjoint terminal events, so their probabilities add. Under a fixed target all its as-yet unchosen words remain legal; when every legal word belongs to the target, completion probability is one.

| Set of allowable seventh moves, uniform within set | Count | Can reach 40 with greedy afterwards | Exact probability of 40 |
|---|---:|---:|---:|
| Every legal word | 440 | 84 | 139/1980 (7.02%) |
| Every strictly nongreedy word | 416 | 84 | 139/1872 (7.43%) |
| Every maximal-degree word | 24 | 0 | 0% |

296 of the 440 words preserve an optimum. The 84 with positive greedy success split into four groups with probabilities 5/9 (24 words), 4/9 (12), 5/18 (36) and 5/27 (12). The top six distinct degree levels all have zero eventual success. Among the 18 words at degree 369, 12 give 5/18 while six give zero. A separate 32-seed release from every legal word reached 40 in 890/14,080 trajectories. The same tie seeds were reused across moves, so treat this as a replay comparison. [Every exact action probability](blind_exact.json) · [Per-move empirical counts](blind_summary.json) · [All 14,080 trajectories](blind_paths.jsonl.gz)

The solver uses uniform maximum-degree ties and one randomized move. We measured a target-specific optimum using a uniqueness theorem and an existing witness. This experiment cannot establish cheaper end-to-end discovery than the prior orbit search, a new general algorithm, or a property of trained policies. The distinction it establishes on this benchmark is between a prefix that *admits* a solution and a prefix from which the actual solver can *reach* one.

## Execution and reproduction

Input source is commit 806577c. The shared checkout had unrelated untracked work; later shared commits advanced HEAD. Input hashes are saved in results.json. The experiment used no trainer, model, external data download, or GPU. Slurm jobs on Trillium CPU under def-zhijing were 3011302 (tri0155, eight seconds), 3011328 (tri0028, eight seconds) and 3011352 (tri0218, eleven seconds). One whole node was allocated per job. The first debug submission was rejected because another experiment occupied the user's debug slot. Its compute retry with eight minutes was rejected by the 15-minute minimum. The successful first submission used sbatch -p compute -t 00:15:00 run.sbatch. Remote snapshots and intermediates are at /scratch/memoozd/rrl/code_trade_probe_20261203. Local independent checks and replay ran on the arm64 Mac CPU. The project preflight reported missing requirements for the historical Lean training stack; the experiments here used C++17 and standard-library Python only.

To reproduce, execute driver.py with the neighboring raw.json and exact.json paths. masks.py and the command in sweep.sbatch use the generated input files, with raw.json in their working directory. The local entry points all_greedy.py, equivalent.py, fork.py, release.py, survival.py (arguments 7 and 11), blind.py, and blind_exact.py use the relative inputs and results. Generate one.json by running deviation with argument 1 on input-0. verify.py independently checks distances, all 14,080 blind paths and 512 paired-release paths, maximizing witnesses and the allowed step of every one-deviation certificate.
