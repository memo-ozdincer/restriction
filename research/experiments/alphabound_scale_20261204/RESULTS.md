# AlphaBound scale: exact 118-wire routing and sharp width-5 relaxation gap

2026-12-04/05. Follow-up to [previous 28-wire exact certificate](../alphabound_weighted_projection_20261204/RESULTS.md), registered concrete hypotheses in [PLAN](PLAN.md). No neural training or API proposer: these are classical mathematical/algorithmic results derived from agent-authored sound abstraction language. No established external SOTA claim.

## Results first

The temporal parity abstraction produced previously unresolved exact optima on five new pinned public input streams, including **118 wires / 845 decomposed interactions** and unrelated **33-wire DNN** and **18-wire QFT**. Both a valid physical route and an independently checked integer/rational lower certificate are present.

| Public QASMBench stream | Wires | Gates | Best prior baseline upper | Certified lower | New best feasible upper | Gap |
|---|---:|---:|---:|---:|---:|---:|
| bigadder_n18 |18|130|113|**80**|**80**|0|
| adder_n64 |64|455|1658|**706**|**706**|0|
| adder_n118 |118|845|5792|**2248**|**2248**|0|
| QFT_n18 |18|306|156|**144**|**144**|0|
| DNN_n33 |33|248|182|**167**|**167**|0|
| dnn_n16 |16|384|62|45|56|11|
| qram_n20 |20|136|167|124|146|22|
| multiplier_n15 |15|246|145|124|139|15|
| sat_n11 |11|252|136|123|136|13|
| qft_n29 |29|812|415|388|391|3|
| qft_n63 |63|3906|1979|1905|1921|16|
| multiplier_n45 |45|2574|2469|1457|2343|886|
| bwt_n37 |37|—|—|—|—|parser rejected|

Baseline upper = minimum independently replayed eight fixed-order barriered SABRE seeds and original h4 meeting planner (30-second cap). H4 timed out on adder118; SABRE best5792 is its baseline. All rows locked before parsing. Strongest recent exact external solvers not executed; baseline statement only. QASMBench pinned source revision357b942396d5c2b7cbc1c229c585a6ef5ccaebac, exact original historical decomposition, fixed identity starting permutation, fixed gate order, adjacent unit-cost swaps on physical line, free final permutation. No interpretation as unrestricted circuit synthesis or arbitrary topology.

### Auditable runtime

| Stream | Primary reduced parity MILP+certificate+decoder (Trillium CPU) | Warm structural fallback, local Mac | Ordered SABRE8 local | H4 local |
|---|---:|---:|---:|---:|
| bigadder18 |1.432s|—|.029s|.031s|
| adder64 |2.737s|—|.131s|3.532s|
| adder118 |12.991s|—|.311s|>30s cap|
| DNN33 |.619s (183 swaps)|.978s (167 swaps)|.029s|.015s|
| QFT18 |60.392s (143‒172)|1.011s (144 exact)|.038s|.004s|
| QFT63 |121.945s (weak cold solve)|56.854s (1905‒1921)|.649s|.063s|

Times on different hosts, no matched wall-clock superiority claim. The warm fallback starts from a baseline route, hence baseline cost/time must be charged in addition to fallback. Upper-bound heuristics are faster on most inputs; exact proof is the additional capability.

## 1. Why the large adders are straightforward now

Same temporal observation graph and parity odd-cycle certificate as previous n28 result. New exact signed-graph reductions accelerate finding explicit Boolean assignments: eliminate degree≤2 vertices with weighted series rule, discard leaves, combine same-sign and opposite-sign parallel edges (cancel opposite signs into constant), lift assignment in reverse. Each eliminated vertex is assigned to satisfy the heavier original incident requirement. For any residual assignment this exactly realizes the min-over-eliminated objective; nevertheless we **do not trust the MIP dual** for physical proof.

Given full lifted Boolean assignment, classify original temporal edges as satisfied/unsatisfied. For each unsatisfied edge, find a path through satisfied edges; the closed cycle is parity-inconsistent. Greedily pack edge-disjoint cycles with six fixed orderings. If necessary, improve via LP packing and weighted shortest-path separation restricted to one unsatisfied edge. Check original-edge parity, even degree, valid rational capacity, and explicit physical route independently.

For adder64, all 706 violations yield edge-disjoint cycles; for adder118 all 2,248 do likewise. **The proof certificates are direct sums of disjoint unit obstructions; no solver proof or LP rounding needed.** Larger exact instances now require no full layout state search. [Raw primary outputs](remote_out/out/), [independent checker](check_scale.py).

## 2. Independent family transfer exposed a useful failure mode

DNN33: cold reduced parity solution cost167 and exact checked cycle lower167, but naive decoder route183. The fixed-assignment monotone completion test found an all-fixed contradictory ordering triple at event7; no transitive route can realize that *particular* assignment with only 167 crossings. This is not proof that every optimal abstract assignment fails. Indeed, warm structural optimization from an existing h4 route obtains a different optimal Boolean assignment and a physical route167. The original assignment was pathological, not the global relaxation.

QFT18: cold reduced parity solve hit 60s; warm signed graph optimization from existing route156 quickly yields abstract/physical144 and checked lower144.

Warm method is intentionally simple: derive actual observation bits from verified baseline route, improve with deterministic one-node and adjacent-pair flips if they reduce original signed graph violation objective; decode by stable partition and check every path. No learned model. This also prevents all-zero fallback from misleadingly weakening primal candidates when a cold MILP fails.

## 3. Sharp width boundary: 4 exact, 5 strictly loose

The previous 868-state finite closure proved that this orientation relaxation is exact for **all** finite pair-interaction streams on four wires. Random streams failed to find a five/six-wire gap (previous240/240). New width5 normalized cost closure using wire relabeling symmetry found a counterexample after processing 944 orbit representative states. Independently re-label the initial order to identity and check via explicit 0-1 BFS in exact permutation state graph vs abstract tournament-bit state graph.

**Eight demands:** (0,4), (2,3), (1,4), (0,3), (1,2), (3,4), (1,4), (0,2).

| Width5 identity-start case | Optimum |
|---|---:|
| Abstract arbitrary-tournament bit flips | **8** |
| Exact physical adjacent swaps | **9** |

Explicit abstract and physical paths plus independent search are saved in [boundary_witness.json](boundary_witness.json), checker [check_boundary.py](check_boundary.py). The abstract objective is equivalent to the temporal observation relaxation because unobserved pair bits may minimize flips independently over observation intervals. Thus **four is the sharp general exactness width of this relaxation** (an isolated extra unused wire can extend the five-wire strict witness to larger widths: projection cannot decrease required original-pair swaps, and unused wires initially/finally aside can be ignored). Do not confuse this theorem with F32's earlier just-in-time theorem.

The finite benchmark success 26/26 and new 5 exact do not imply universal tightness. This genuine boundary sharply separates structure-specific certificate wins from generic exact optimization.

## 4. Negative results / competing methods

- Cold parity MILP on several unrelated larger families reaches no incumbent or times out; weak all-zero fallback is preserved, not omitted.
- Multiplier45 consumed over its nominal solver time limit in preprocessing, so own CPU job was cancelled after 4m05s with other outputs complete. Warm fallback recovers partial bound/route1457‒2343; no exact result.
- DNN16, QRAM20, multiplier15, SAT11 and larger QFT show unresolved gaps despite substantial improvement in many uppers.
- Original temporal cycle packing is classical signed graph / cost partitioning, and pair-order inversion counting is established in [Mulderij et al. 2020](https://arxiv.org/abs/2009.08748), [storyline crossing minimization](https://arxiv.org/abs/1608.08027), [revised storyline ILP](https://arxiv.org/abs/2409.02858). Novelty of compressed signed observation graph or this exact width boundary remains to be independently adjudicated. No claim of P=NP, strongest external mapper superiority, or learned theorem discovery.

## 5. Provenance and exact verification

- Local extraction of pinned QASM from sparse repository git objects: [extract.py](extract.py), [input manifest](inputs.json), source hash and decomposed interaction list per row. Public QASM source itself is reconstructible from pinned git and intentionally excluded from duplicated artifact commit.
- Remote snapshot /scratch/memoozd/rrl/alphabound-scale-20261205, Slurm CPU job3024674, def-zhijing debug tri0783, 192 CPUs, elapsed4m05s (13.07 CPU-hours whole-node charge). Used scipy-stack/2026a and uv with scratch cache. [Accounting](sacct_3024674.txt), [launch script](sweep.sbatch), exact local/remote SHA checks. No active jobs.
- Independent checker reconstructs original temporal graph from input by per-pair observation ledger, verifies parity and even degree of each cycle, rational capacity and lower, assignment cost, every adjacent swap and gate. [Verified summary](verified.json).
- Original QASM reparse using historical Qiskit parser confirms source SHA, exact decomposed streams, and direct original verifier replay for every saved new physical route: [qasm_recheck.json](qasm_recheck.json).
- [Baselines](baseline_out/) preserve all eight verified ordered SABRE paths for each parsed row and h4 paths where completed, with timings/timeouts.
- [Raw new primary outputs](remote_out/out/) and [fallback outputs](fallback_out/) retained. See [PLAN](PLAN.md) for interventions before outcomes.
- Compiled executables and duplicated extracted public QASM files are excluded via gitignore. No new model/checkpoints or learned policy.

**Decision:** larger scale and mathematical boundary questions both pass. Five new public exact results, including 118-wire adder. The stronger learning claim of AlphaBound remains open; next research should synthesize sound abstractions on a fresh domain (rather than continuing to polish already solved adders), and compare learned proposer against symbolic enumeration.

### QFT triple-motif certificate follow-up (negative)

The near-tight QFT29/63 roots motivated an interpretable certificate grammar containing every logical triple's three-observation odd cycle plus initial-order root cycles, combined with previously packed cycles. All constructed candidates passed exact odd parity/even degree checks. QFT29: 8,463 cycles / 410,217 edge incidences, QFT63: 85,504 cycles / 9,812,488 incidences. Both LP solves exceeded the 60s cap without returning a primal certificate. Preserve the already verified gaps3 and16; no stronger claim. [Code](qft_motifs.py), [QFT29 log](qft29_motifs.log), [QFT63 log](qft63_motifs.log).
