# Sound-by-construction AlphaBound: exact 28-wire routing unlocked

2026-12-04, dedicated ADAM worktree. Agent-proposed certificate grammar, deterministic symbolic enumeration and residual-guided separation, **no learned policy or model API training**. This is a strong mathematical first-contact consequence, not yet evidence for AlphaBound as a superior learned discovery method. [Registration and stage-by-stage motivation](PLAN.md).

## Headline

| Fixed-order line routing | Archived lower | Archived feasible upper | Pair-tariff lower | Temporal parity lower | Verified new route |
|---|---:|---:|---:|---:|---:|
| QASMBench adder_n10 (65 decomposed CNOTs) | 18 | 21 | **21** | **21** | **21 optimal** |
| QASMBench adder_n28 (195 decomposed CNOTs) | 65 | 332 | **158** | **158** | **158 optimal** |

The 28-wire exact result closes the entire previous 267-swap gap: lower bound improves 2.43×, upper improves 52.4%, and no full-width state-space search is needed. Old ordered SABRE upper 379, unbarriered SABRE 166 (different broader allowed scheduling); neither is claimed the strongest external solver. We re-parsed the *actual* pinned original QASM with the old Qiskit environment, verified SHA-256 and exact decomposed interaction streams, and replayed every swap/gate via the original routing verifier: all 195 gates legal, exactly 158 swaps. [QASM verification](qasm_recheck.json), [158-swap route](parity_route.json).

Precise scope: fixed identity initial permutation, fixed archived total order of the qasm2 decomposition into one/two-qubit gates, physical path topology, adjacent swaps unit cost, free final layout. It does **not** solve optimal synthesis with gate commutations, free initial layout, non-SWAP alternatives, arbitrary hardware, or all 28-wire adders.

## 1. Pair-tariff certificate discovery

Generalize the old uniform four-wire projection by assigning each logical pair an independent 0/1 swap tariff. Project an actual route by erasing all other wires; a full movement is either a local adjacent swap of that logical pair or a no-op. The exact projected tariff minimum is a lower bound on the corresponding full-route charge. Rational nonnegative pattern weights with aggregate price per full logical pair <=1 produce a valid integer-ceiling lower bound.

The local cost DP uses weighted Kendall distances: every inverted pair must cross; insertion sorting realizes exactly those crossings. Backward minimum over all allowed layouts yields exact projection costs including zero tariffs. Enumerate all 63 nonempty masks, remove zero-cost and support-dominated columns, solve LP packing. This is not restricted to the earlier just-in-time theorem.

| Public input | Old uniform root lower | New binary tariff root lower | Old A* expanded | New A* expanded | Exact optimum |
|---|---:|---:|---:|---:|---:|
| adder_n10 |18|21|810|0|21|
| dnn_n8 |3|8|34,275|31,497|19|
| hhl_n7 |27|27|147,353|147,263|52|
| sat_n7 |17|21|25,345|26,616|28|
| ising_n10 |0|0|0|0|0|
| adder_n28 |65|158|not run|not run|158 (via next method)|

The original A* solver, incumbent, and branch order are unchanged; it reproduces all five archived expanded counts for the uniform control. Search timings on this local Mac are tiny/noisy; median 2× downstream runtime target not met, and SAT expands more despite stronger root LB. Root n28 enumeration 21,397 positive/non-dominated columns including 6,385 uniform; 56 unique sorted compressed projected sequences; 0.302s enumeration + 0.122s full LP. The residual-guided column selection reaches the same LP eventually in 20 LP solves (up to 64 additions per round); random 100-round baseline does not converge. This does not establish discovery-compute superiority; all cost evaluations are already paid by the symbolic enumerator. [All exact weights and raw timings](results.json).

Independent Dijkstra checker uses explicit permutation graph in token-order coordinates, not inversion metric implementation. All active columns verified; total exact n28 charge **31599973/200000=157.999865**, ceiling158, maximum pair charge1. n10 exact charge21. [Check output](check.json).

A simpler initial betweenness pair-cover LP/MILP (each third wire between initially demanded pair forces at least one adjacent-pair relation crossing) gives n10=10, n28=124, strictly weaker than new tariffs. Wider unweighted and dual-price threshold mask proposals for 5 and 6 wire projections yield zero violated columns over more than 1.5 million candidate evaluations; no improvement over158. [Crossing baseline](crossing.json), [wider negative](wider.json).

## 2. Temporal parity relaxation: why this instance is solvable

The failed larger-pattern stage motivates a different abstraction. Let q(a,c) be a bit representing whether wire a is after c. At each next required gate (a,b), every third wire c must be on one side of both operands, hence q(a,c)=q(b,c). Represent their common value with one Boolean vertex for that (gate instant, third wire). For each unordered logical pair, list the instants at which its orientation is observed (one member is a gate operand, the other is a third wire). The parity of the pair's relative order between consecutive observations determines whether at least one swap of those two logical wires is necessary. The same statement applies from initial identity order to the first observation. This induces a signed edge between observation vertices, with sign corrected for whether the sorted pair orientation is inverted. The initial-order vertex is fixed zero.

Every concrete routing trajectory induces a Boolean assignment. A violated signed edge necessarily incurs >=1 physical swap of its logical pair between its two observation instants. Each pair's counted intervals are disjoint; different pairs count different physical swaps. Therefore the signed-edge violation sum lower-bounds total swaps even when global transitivity of relative orders is omitted.

An inconsistent cycle (more generally any even-degree closed edge subgraph with sign XOR1) guarantees >=1 violated edge. Nonnegative rational weights on such cycles, with summed weight<=1 per temporal edge, certify a lower bound. Discover cycles by LP separation and shortest paths in the doubled parity-layer graph. Independently check graph construction, parity, degree, rational edge loads, and explicit feasible assignments. No trust in floating LP/MIP optimality is needed.

| Adder | Observation vertices | Temporal edges | Cycles in final search LP | Active cycle witnesses | Certified lower | Boolean assignment cost |
|---|---:|---:|---:|---:|---:|---:|
| n10 | 457 | 912 |157|21|21|21|
| n28 | 4,447 | 8,892 |2,020|228|158|158|

On n28, two separation rounds: first 138, second 158, about 6.47s total on local CPU. HiGHS MILP finds explicit assignment costing158 in about0.73s. This assignment is independently checked, so it proves the relaxed optimum together with the cycle certificate. No full layout variables or transitivity constraints used.

## 3. Unexpected primal consequence: exact route from relaxed solution

The relaxation discarded transitivity, so equality with true routing optimum was not assumed. We tested the pre-registered decoder: at each gate, stably partition the current layout's nonoperands into left/right groups per the solved side-of-gate bits, place operands between the groups in their current order, and use insertion-sort adjacent transpositions to realize this layout. It guarantees legal adjacency but can incur extra swaps from relative orders omitted in the relaxation. **Unexpectedly both adders cost exactly the relaxation lower bound**. All 195 n28 interactions are replayed from the actual original QASM. Thus this is an exact optimality proof for the larger instance, independent of solver's MIP bound and independent of the first projection-based lower certificate.

[Temporal certificates](adder_n28-temporal.json), [Boolean witness](parity_witness.json), [route](parity_route.json), [integer checker](check_temporal.py), [checked results](temporal_check.json).

## 4. Other relaxation controls

A standard unrolled relative-order LP with simultaneous triangle inequalities yields n28=151 and n10=19. Adding the parity cuts raises it to 158/21, but further violated triangle cuts did not raise either. Exact rational box-corrected dual verification for every saved round passed; no claim that no stronger abstraction exists. [Unrolled LP](transitive.json), [combined](combined.json). Retain the stage's negative result; it was useful for discrimination but is unnecessary to certify the solved adders.

Operational debug: initial bounded LP used x<=1 and the dual weight extraction needed an avoidable denominator inflation where upper-bound multipliers were active; fixed by dropping redundant upper bounds, preserving raw debug logs separately. MILP numeric assignment serialization fixed after ndarray int64 failed, and one file-name issue in combined script corrected. No scientific parameter altered by these fixes.

## 5. Prior art and claim limits

- [Mulderij et al., exact implicit-SWAP ILP](https://arxiv.org/abs/2009.08748) already uses pair-order variables and inversion-count objective for line routing; [nearest-neighbor compliance study](https://www.nature.com/articles/s41598-024-73882-y) similarly formulates this problem. Do not claim pair ordering or inversion accounting is new.
- [Storyline crossing minimization](https://arxiv.org/abs/1608.08027) is directly related, with exact results on >100 lines/interactions. [Algorithmic theory of qubit routing](https://arxiv.org/abs/2305.02059) studies complexity/algorithms on paths; [De Meijer et al.](https://pure.tudelft.nl/ws/portalfiles/portal/264346667/1-s2.0-S1572528625000489-main.pdf) extends exact method design.
- Pair tariffs are sound cost partitioning, not a general new principle. Odd-cycle cutting is established combinatorial optimization. The compressed side-of-gate graph, exact dual certification and 28-wire matching optimum are the concrete contribution **under the specified contract**, priority not established. A stronger classical exact solver may already solve this case. No proof of neural discovery efficiency.

## 6. Reproduction/provenance

Local Mac, Python 3.14, NumPy2.4.2, SciPy1.17.1. No training, GPU, or cluster jobs. Source parent checkpoint 4e00026d3c170e6f8aae35a2c13a8e69075e6ca0; concurrent other agents' edits not used. Original historical data in ../consequence_routing/{scale.json,meeting.json.gz,certificates.json,astar.cpp}. Local original QASMBench checkout /tmp/rrl-qasmb-consequence and existing /tmp/alpha-qiskit environment used only for QASM SHA/replay. The standalone checkers use Python integer/Fraction or sparse-array inputs; the proof obligations are independent of model labels. Run from this directory: python3 run.py; python3 compare_crossing.py; python3 wider.py; python3 check.py; python3 parity_witness.py; python3 temporal.py; python3 route_from_parity.py; python3 transitive.py; python3 transitive.py --combined; python3 check_temporal.py. Rebuild C++ A* locally as run.py does; binary not an artifact to track.

The gate for a stronger valid larger bound is passed, with a much stronger consequence than anticipated (exact optimum). The separate median runtime and learned-comparison gates are not established. Next high-value question is whether small sound abstraction operators, combined by a genuine learned proposer, discover equivalent or stronger certificates more efficiently than deterministic search across unseen problem families. Do not immediately re-tune tariffs or claim this classical result proves AlphaBound's learning advantage.

## 7. Out-of-family transfer without changes: 24/24 exact lower bounds

Surprising stronger result: the same temporal orientation grammar, unchanged cycle separator and decoder were tested on the entire 24 previously archived eligible non-adder public panel (all have independent exact ground truth). **24/24 lower certificates equal the true optimum. 23/24 direct recovered routes also attain it.** One timeout: HHL n7, MILP capped at30s returns a relaxed assignment cost54 and decoded route54, but the checked cycle lower52 matches archived independent exact route52. No need to trust MILP optimality. Including both adders, 26/26 instances have matched exact lower bounds against known/certified feasible routes, 25/26 from the new decoder itself; adder_n4 excluded because no additional same-family tuning was desired.

| Selected nontrivial non-adder | Certified lower | New route | Exact reference |
|---|---:|---:|---:|
| DNN n8 |19|19|19|
| HHL n7 |52|54|52|
| SAT n7 |28|28|28|
| QAOA n6 |18|18|18|
| Error correction n5 |7|7|7|
| PEA n5 |8|8|8|
| Simon n6 |5|5|5|

Full [transfer raw evidence](transfer.json), [stdout](transfer_stdout.txt). This is broad on the previous archived benchmark panel, but not an independent distribution of arbitrary sequences. No universal tightness claim; no external comparison to strong recent exact solvers. Decoder time includes parity MILP capped30s, and certificate search computation. DNN total1.054s, SAT5.857s, HHL30.929s. Old small exact A* can be faster, so claim improved structural scale feasibility on n28, not uniform runtime superiority.

## 8. Random boundary audit

No strict relaxation gap found in 240 preregistered random gate streams (80 each n=4,5,6, length4/8/12/20). Exact permutation DP cost equals a feasible solved Boolean relaxation assignment on these generated streams. This is not a proof of universal exactness and does not exclude solver search bias; [raw stream outcomes](boundary.json).

## 9. Finite-width general theorem

The no-gap random audit motivated an exact closure test, independent of MILP and cycle separation. Encode every relative-order bit vector (including cyclic tournaments) as a state; permit changes with Hamming distance, and require for every third wire that the next gate's operands are on the same side. For valid total-order states the exact physical suffix DP instead uses permutations and Kendall distance, demanding true adjacency. Hamming minimization over arbitrary tournaments is exactly the temporal orientation relaxation: independent unobserved pair bits can be filled between consecutive observations with the minimum number of flips, achieving the graph objective, and the same in reverse.

At width4 there are 64 binary tournament states and 24 actual permutation states. Paired normalized suffix vectors, starting from the zero suffix, close after **868 distinct paired states**. At every one of the 868×6=5,208 transition checks the abstract costs are identical to exact physical costs at every actual starting permutation (24 comparisons each). The normalized vectors share the same identity offset, so induction preserves total costs under arbitrary next-gate prepending. Thus the temporal orientation relaxation is exact for **every finite width4 ordered pair-interaction stream, any valid starting permutation, free final layout**. [Finite checker](finite_closure.py), [closure count](finite_closure.json). This theorem does not establish exactness at width>=5, nor that every optimal abstract witness decodes with no extra swaps; the random and public-panel evidence remain empirical instance results. It is distinct from the prior just-in-time movement theorem.

For priority context, [Dobler et al., Revised Storyline ILPs](https://arxiv.org/abs/2409.02858) already studies ordering variables and crossing optimization on the equivalent generalized storyline problem; examine its relaxation compression and equality elimination more closely before claiming novelty of the temporal graph or width4 theorem.
