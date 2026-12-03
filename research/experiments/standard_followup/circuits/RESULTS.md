# Circuit follow-up

**Cut the four-wire learned compression advantage. Keep a programming challenge about circuit representation.** A simple estimate of how likely the next proposal is to shorten a CNOT word beat the learned rule on every one of 128 root averages. On an independently verified 128-input priority encoder, a balanced implementation fit in 112 lookup tables at six levels. Exhaustive search over 125 short synthesis recipes starting from the published baseline reached 136 lookup tables at 21 levels. Both implement exactly the same priority encoder. The open opportunity is discovering the more useful starting structure with a learner. These experiments establish examples and classical controls.

## 1. Why the old learned CNOT tie-break looked promising

Frozen ordinary seed42, same held-out roots as the previous study, eight fresh proposal streams per root. Each of the nine arms saw 32 proposals plus no-op at each of 24 decisions. All minimize immediate change in length and discard no-op when a real minimum-cost edit exists. The scorer chooses between ties. The gate proposals after diverging choices can differ. The two classical scorers inspect the effects of their candidate edits and incur extra computation.

| Tie-break | Mean final gates |
|---|---:|
| Uniform | 15.382 |
| Learned length terms | 15.392 |
| Learned length + local edit identity | 15.004 |
| Also use two left gates | 14.971 |
| Also use two right gates instead | 14.840 |
| Full learned context | 14.731 |
| Randomly permute full context contributions between tied edits | 15.032 |
| Classical expected immediate shortening of the *next* raw proposal | **11.202** |
| Score commuting cancellations first, then that expectation | **11.152** |

The earlier exhaustive control asked for the single best available next shortening. The new score computes the expected positive gate reduction of **one draw from the proposal generator**, summing over positions, window lengths and possible equivalent replacements. Every tied candidate has the same length, so the number of windows cancels. This distinguishes a word with one good next edit from a word exposed to many good next edits. Both classical arms beat full learned scoring on every root averaged over its eight draws. The historical full-context advantage against length-only is genuine. The stronger control eliminates the case for unusual long-range planning. Direct commuting cancellation on the untouched roots averaged 17.438 gates.

**Read one actual trajectory comparison.** Root 5, draw 4 reached 12 gates under the full learned scorer while uniform, length, edit-identity, left-only and shuffled context ended at 18. Both classical scorers also ended at 12. This case was selected on learned-versus-ablated gaps. Every edit and final gate sequence is in the compressed traces. The independent Python checker evaluated all 16 possible input bit patterns for each unique local replacement and for each endpoint. 9,216 complete trajectories, 221,184 chosen edits, 7,077,888 random candidate proposals. The two classical arms performed 351,408 extra tie-candidate valuations in total. No equal wall-clock or faster-inference claim. [Trajectory summaries](tie_summary.json) · [Learned and ablated traces](tie.jsonl.gz) · [Classical traces](classical_tie.jsonl.gz)

## 2. Published whole EPFL circuits

The five actions were Berkeley ABC balance, rewrite, rewrite -z, refactor and refactor -z. We replayed all 156 prefixes of length 0 through 3 separately from the original AIG on each of eight whole circuits. The greedy path selected lowest AND count, then depth, then action index. The standard resyn2 script uses ten passes.

| Whole circuit | Initial ANDs | Best up to three passes | Greedy three | resyn2 |
|---|---:|---:|---:|---:|
| ctrl | 174 | 107 | 108 | 108 |
| int2float | 260 | 212 | 213 | 214 |
| router | 257 | 189 | 200 | 177 |
| cavlc | 693 | 664 | 670 | 662 |
| priority | 978 | 661 | 715 | 676 |
| adder | 1,020 | 1,019 | 1,019 | 1,019 |
| bar | 3,336 | 3,141 | 3,141 | 3,141 |
| sin | 5,416 | 5,097 | 5,108 | 5,039 |

Every best area was reachable along a path with nonincreasing AND count. Only router required a neutral step to hit its minimum under this menu and short horizon. Balance left the 257 ANDs intact while depth fell from 54 to 27. Refactor -z then rewrite reduced it to 215 then 189 ANDs. A strictly area-decreasing policy could reach 199. A standard longer script reached 177. The observation supports transient opportunities in real circuits and defeats the stronger claim about an obligatory worsening step.

Four circuits had equal-area, equal-depth, equal-length prefix pairs that reacted differently to the same next command. Three had a pair where no common action minimized both next areas. On int2float, rewrite -z then balance and rewrite -z then refactor -z both produced **220 gates at depth 15**. For the first circuit, the possible next areas in action order were **220, 220, 219, 217, 217**. For the second they were **217, 216, 215, 220, 220**. Identical scalar metrics discard decision-relevant information. The incomplete observation does not imply that a normal graph-aware learner misses it. On ctrl, paired 121-gate, depth-nine AIGs became 81 at depth 13 versus 88 at depth 8 under one identical compress2rs script. Both endpoints passed ABC combinational equivalence checking. We checked 41 initial witness/standard endpoints and all 120 downstream endpoints. [All prefixes](epfl.json) · [Classical continuation traces](downstream.json)

## 3. Priority encoder under the actual size objective

The 128-input priority encoder reports the highest active input's index and whether any input is active. We followed 125 three-action prefixes with the identical compress2rs script and area-oriented six-input LUT mapper. The unprefixed original went from 978 ANDs to 474, then mapped to 159 LUTs. Forty prefixes finished their first three actions with fewer ANDs than the eventual LUT winner. Sixty-eight of 125 prefixes beat the empty start's 159 LUTs, so beating that starting point is common for a uniformly chosen recipe. A deployed search pays for evaluating prefixes. All 126 final mapped networks passed formal equivalence. The supplied benchmark solution passed independently using input/output order because its port labels differ. [Full recipe trajectories](priority.json)

| Construction | ANDs before compress2rs | ANDs after | Final LUTs | LUT levels |
|---|---:|---:|---:|---:|
| Original, no prefix | 978 | 474 | 159 | 15 |
| Greedy three-step prefix | 715 | 457 | 160 | 19 |
| Lowest-AND three-step prefix | 661 | 404 | 141 | 24 |
| Best mapped three-step prefix under exhaustive search | 749 | 397 | 136 | 21 |
| Serial priority scan | 889 | 367 | 133 | 41 |
| Balanced priority mux tree | 487 | 391 | 118 | 7 |
| Balanced tree sent directly to mapper | 487 | — | **112** | **6** |
| Published EPFL size implementation | — | — | **86** | 40 |

The winning recipe was rewrite -z, refactor, refactor -z. Its successive AND counts were 978, 857, 777, 749, then 397 after standard compression. The constructive test built each half's local index and presence flag, and chose the higher half's index whenever its presence flag was true. That elementary balanced graph beats the best recipe from the original graph on both LUT count and depth. Compressing the balanced circuit reduced its AND count by 96 while **increasing** mapped size from 112 LUTs to 118. A learner rewarded on intermediate AND count could thus improve the proxy and harm the final goal. The small exhaustive recipe budget, single mapper/settings, common prefix menu, short horizon and alternative start designed by hand bound these conclusions. The 86-LUT result is a feasible published size result, external to our search. Other implementations can trade depth for area. [Directly synthesized designs and formal checks](constructive.json) · [Official EPFL implementation table](https://github.com/lsils/benchmarks/blob/82d8cc6910419298e713a46644ed59fd3df53038/best_results/README.md)

**Disposition.** Archive the CNOT learned-context effect as a local ablation, and cut its solver claim. Keep the int2float matched representations and the priority encoder proxy reversal as empirical examples for testing a future learner that can choose or construct its own representation. This cycle supplies no evidence of an RL advantage on whole EPFL designs. AIG search over whole circuits uses a different action space from generative AIG construction from truth tables studied by ShortCircuit. [ShortCircuit](https://arxiv.org/abs/2408.09858)

## Reproduction and accounting

Local arm64 macOS 26.6.2 CPU. Source revision 24101e29c635210cffa598e4675faab765a5cbcb with unrelated uncommitted work in the workspace. No model updates or scheduler jobs. Local preflight reported unavailable Trillium Lean, CUDA and Ray paths; all used CPU compilers, interpreter and ABC were available. [Registered questions and decision rules](PLAN.md). Seed42 weights and evaluation roots are tracked in ../../alchemy_compression. The submitted four-wire source and EPFL release hashes below identify exact inputs. External ABC and EPFL are pinned by ../../aig_initial/setup_tools.sh. ABC cd837e9fada8d483b3729569b1b61faa24c5ee5d, EPFL 82d8cc6910419298e713a46644ed59fd3df53038. All ABC script witnesses replay directly from the published design. The AIG enumeration initially stopped because ABC omits port names on serialization by default. Keeping original names with write_aiger -s enabled name-matched CEC. The shipped best BLIF uniquely uses generated port names, so its check used positional CEC.

From this directory, run the scripts below. The final three consume epfl.json or the same ABC layout. Wall seconds in epfl.json are per circuit and overlap. Four local threads were used for ABC batches. CNOT seed formula is 99177601 + 9973 × root index + 113 × repetition; only the score shuffle uses a separate stream.

```sh
python3 run_tie.py
python3 epfl.py ../../../../../circuit-tools
python3 downstream.py ../../../../../circuit-tools
python3 priority.py ../../../../../circuit-tools
python3 constructive.py ../../../../../circuit-tools > constructive.json
```
