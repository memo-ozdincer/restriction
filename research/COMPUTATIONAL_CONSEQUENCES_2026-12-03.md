# Which interventions changed the answer or its cost?

## Keep compiler-aware selection on the frozen circuit solver

Generate eight candidate CNOT circuits using the project's existing AlphaCNOT decoder. Legally commute gates to expose small linear subcircuits, replace each with its shortest equivalent on up to five wires, and rank the finished candidates by gate count. This leaves the model frozen and all gates fully charged. On the locked panel of 100 previously unused invertible eight-wire matrices, every returned circuit was checked on all 256 inputs.

| Locked inference method | Mean CNOT gates | Model calls | Warm seconds for all 100 |
|---|---:|---:|---:|
| 50 proposals, select by raw length | 18.83 | 111,379 | 11.10 |
| 50 proposals, compile only the raw winner | 18.31 | 111,379 | 10.24 |
| 8 proposals, compile only the raw winner | 18.90 | 17,982 | 1.52 |
| 8 proposals, compile all before selection | 18.26 | 17,982 | 2.17 |

On locked matrix 56 the 20-gate raw winner stayed at 20; a 26-gate draft reduced to 19. Across 35/100 targets, even compiling all ties for the shortest raw draft missed the eventual best. On 19 targets every winning draft was initially at least two gates longer. These counts use the best eligible candidate among the eight samples, not a claim about the global minimum.

The timings are separate local CPU executions and include verification. With cold compiler-table startup the last arm took 3.60 seconds. With the same eight drafts, compiling before choice saves 64 gates summed over 100 matrices. Against fifty with the finalist compiled, the difference is only five gates, with 24 individual wins, 56 ties and 20 losses. The clear advantage is model-call efficiency at comparable gate cost. Four compiled candidates averaged 18.92 on the locked panel and missed the original 50-raw target. Random legal reordering was competitive with the targeted scheduler on earlier panels. An enlarged classical PMH portfolio is also competitive at a higher tested search budget. The result is relative to our decoder using the public weights; exhaustive verification establishes functionality, with global minimum CNOT counts unknown. Small-window resynthesis itself has published precedent. [Method and raw circuits](experiments/consequence_circuit/README.md) · [Independent audit and stronger baseline](experiments/consequence_critique/README.md) · [Prior local CNOT synthesis](https://quantum-journal.org/papers/q-2021-11-16-580/)

A separate 100-matrix test tried screening with a cheaper four-wire compiler and sending only two proposals to the full compiler. It saved 74% of full-compiler calls but changed total warm time from 0.727 to 0.709 seconds and raised mean gate cost from 18.46 to 18.64. The extra stage offered little wall-time benefit. [Shortlist audit](experiments/consequence_critique/shortlist.json)

## Keep the four-wire projection as an exact-search bound

Removing qubits from an execution on a line leaves a valid execution for the selected qubits. Count the minimum remaining cost in overlapping four-wire projections, then combine their bounds so that no actual swap is charged more than once. On the public ten-wire adder, proving the fixed-order minimum of 21 swaps took 810 A* expansions. A distance-only bound needed 713,309. Greedy pair-disjoint four-wire projections needed 34,501 and optimal integral pair-disjoint selection needed 4,363. The same fixed fractional method also reduced the SAT circuit's count from 97,906 to 25,345, but barely changed the DNN search. At width 28 the certified lower bound is only 65 against a verified ordered route of 332. Qiskit SABRE can reorder independent gates and produces a 166-swap implementation of that larger adder under its broader interface. Apply the bound to certification with stated constraints. A general quantum compiler acceleration remains unestablished. [Exact routes, variants, setup time and scaling](experiments/consequence_routing/README.md)

## Keep a test for when to leave a code-search neighborhood

On the published 159-word constant-weight code, automatically identify a fixed set of 148 words and ask whether any configuration of the other words can reach size 160. A clique feasibility test handles the question directly. Even allowing *any two* of those 148 words to leave and rebuilding all the mobile words fails across all 10,878 pairs. A larger code must abandon at least three specific-set members. This gives a constructive constraint on the next search, plus a test for when to terminate futile refinements. The 94,016-state diagnostic took around 1.13 seconds against 1.88 for compiled breadth-first search on that particular case. No 160-word construction emerged. [Code-search tests and public data](experiments/consequence_codes/README.md)

## Drop retiming as a general recipe for widening sorters

Across 14 published targets, joint retiming and fixed-schedule synthesis reached the same three published costs. Two selected instances appeared to favor retiming when every new gate was forced to touch the new input. Allowing a single ordinary comparator between two old wires erased the advantage in both. The restricted use case is incremental compilation with genuinely locked resources. No better published sorter was found. [All construction attempts and resource limits](experiments/consequence_widen/README.md)
