# Replaying the classical refutations

Run from this directory with Python 3 and a C++17 compiler. The local measurements used an Apple M1, arm64 macOS, Python 3.14.6 and Apple clang. The source worktree started clean at 441e6a40d76c44a7c8ce42188214ed9414bc074f. Only this experiment and its project index entries were added. All generators and budgets are in the tracked source. Random matrix seeds come from the published benchmark rows; the other mathematical runs are deterministic. There is no model training. The repository preflight reported missing historical Lean-training requirements; all exact-math programs ran independently.

| Evidence | Replay |
|---|---|
| Token census | `python3 token_swaps.py` |
| Exact XOR tables and paired refutations | `python3 xor.py` then `python3 xor_weighted.py` |
| Published XOR suite and Laderman | `python3 xor_external.py inputs/certified.jsonl` |
| 55-addition tensor | `python3 factors55.py inputs/factors55.json` |
| Ten-input frontier, byte minor | Compile with `c++ -O3 -std=c++17 xor_frontier.cpp -o /tmp/ab-xor`. Run `python3 frontier.py /tmp/ab-xor`, `python3 frontier_deep.py /tmp/ab-xor`, and `python3 mds_byte.py /tmp/ab-xor`. The first script independently replays feasible gate witnesses and checks decisive budgets against table optima. |
| MDS family and AES lower bound | `python3 mds.py` and `python3 minors.py` |
| Sorting suffixes | `python3 sorting.py` |
| Codes | `python3 replay_codes.py` checks the frozen twenty seeds. `python3 codes.py` repeats cell selection on the live table. `python3 code_four.py` checks the radius-four shell. |
| Nonlinear controls | `python3 nonlinear.py` and `python3 gold.py` |
| Gold cube and related field maps | `python3 gold_orbit.py` (optional argument 5 or 30). Compile `c++ -O3 -std=c++17 gold_search.cpp -o /tmp/ab-gold`. Run `python3 gold_exact.py /tmp/ab-gold gold-orbit.json` or pass `orbit-5.json` or `orbit-30.json`. |
| Independent nonlinear certificates | `python3 gold_certificate.py` evaluates the cube construction and refutes six gates without symmetry. `python3 inverse_check.py` checks seven-gate inversion closure after the validated first-gate symmetry. |
| Distributed inverter boundary | The archived Slurm script, worker and source digests are in this directory. The run directory on Trillium CPU is `/scratch/memoozd/rrl/alphabound-inverse5-20261205-a`. Account `def-zhijing`, partition `debug`, 192 CPUs, job 3027636. |

The compressed XOR table format is a space-separated list of distinct target masks, a tab and the minimum gate count. Bit i selects input i. An empty list is allowed. JSONL files hold one result per case or tested budget. A cap returns UNKNOWN. Wall times are sampled measurements and are machine-dependent.

Run `python3 verify_field.py` for both explicit seven-gate circuits and their 14-gate inversion composition. Run `python3 check_shards.py` to check the completed budget totals and shard inventory.

## External inputs

- The benchmark digest of the full upstream certified JSONL file is `68886f6bd0d4604c31927981a5b317202d703612fbabeebad462121b9b3e29db`. The compact extract here retains the instance name, generation settings, published optimum and fingerprint needed for every replay. [Benchmark snapshot](https://github.com/Rohan-Pandey1729/refutation-gap/tree/01349f1b0ee39aef4d9bcf9d75233df6f859eab8)
- Laderman's coefficient array is from the pinned text file. The 55-addition data retain only coefficient matrices from the authors' certificate, whose full SHA-256 is `91c36b1165a71d4ba78cd8eb9c51ef9666d05e9162fdef5cba28d1d697a17dff`. [Laderman source](https://github.com/werekorren/fmm_add_reduction/blob/4fb9b38f009f1ee24bab1f40f253902328184517/algorithms/other/Laderman-333-23-98.txt) · [55-addition source](https://github.com/trylogical/cn122_add55/blob/34949f9ce50a89a5ad6b47a17f5834ad5a87a2fb/search_runs/cn122_add55/certificate.json)
- The December 5 Brouwer page snapshot had SHA-256 `c15b4a52969c5227272a349a92f47cb7c1b74524f436f3e98880a0f90547ea49`. The individual seed paths and hashes are in codes.jsonl. The frozen seed files permit offline replay. [Table and original constructors](https://aeb.win.tue.nl/codes/Andw.html)
- The sorting input is the comparator list under N14L51D10. [Dobbelaere network](https://bertdobbelaere.github.io/sorting_networks.html#N14L51D10)
