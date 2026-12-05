# Paper 1A — unified quantum and AlphaBound synthesis evidence
**Status:** quantum import complete at `21e03b13`; AlphaBound import complete at `7f0b2447`, final two-write and routing evidence identical to `441e6a40`. This is the active synthesis evidence reconciliation, not a revised PDF. [Source handoff](../paper1_quantum_handoff/SYNTHESIS_1A.md) · [Paper 1A discovery round](DISCOVERY_ROUND_20261205.md) · [ownership map](PAPER_CONTAINER_ROUTING.md). The original checkpoint remains frozen and the new paper will not count F32 routing as a contribution.

## One mathematical story: lower bounds lose global compatibility, but richer exact projections can be cheap enough to matter
All-to-all, fixed labels, ancilla-free, unit CNOTs unless explicitly topology-constrained. Distinguish mathematical admissibility, exact-distance tightness, finite proof enumeration, search complexity and actual elapsed time.

| Bound, complete GL5 (9,999,360 matrices) | Tight count | Residual gap sum |
|---|---:|---:|
| Literal BFJ | 2,376,038 | — |
| BFJ + missing control | 3,300,218 | 7,702,202 |
| Add causal/multiplicity relaxation | 3,307,343 | — |
| Coordinate hyperplanes only | 6,298,991 | 3,775,717 |
| All hyperplanes only | 7,894,241 | 2,118,087 |
| + transpose | 8,607,696 | 1,399,532 |
| + BFJ/missing control | **8,646,568 (86.4712%)** | 1,359,412 |
| One Bellman lookahead | 9,617,780 | 381,580 |
| Two Bellman lookaheads | 9,979,900 | 19,460 |

**Deduplication:** The 86.4712% row is the same finite population and mathematical bound in both the existing Paper 1 and quantum results. Likewise the causal/multiplicity +7,125 row is one numeric improvement, not two additive ones. Keep both independent implementations/provenance, but one claim and one population count. The Bellman rows are quantum-only additions; standard lookahead using full finite exact table data is a diagnostic, not a scalable solver result. [Quantum projection census](../../experiments/quantum_jit_next_20261205/cnot/RESULTS.md), [Paper1 quotient implementation/proofs](../../experiments/paper1_obligation_discovery_20261205/RESULTS.md), [GL5 comparator discrepancy](../../experiments/paper1_gl5_bounds_20261203/RESULTS.md). Literal BFJ uses 2,376,038 vs published 2,313,398 tight; exact-distance histogram agrees. Do not call this a published error.

**Global obstruction:** the packed matrix 6795938, rows [2,21,12,15,6], exact distance 10, every proper linear restriction individually has a completion of length ≤8 in both orientations. Disjoint radius-four identity and radius-five target balls certify no length≤9; 10-gate path and 62 verified hyperplane completion paths. Every proper subspace lies in a hyperplane. The fiber is M(I+v wᵀ) with wᵀv=0. This proves limitation of max of individual restriction costs, not of joint subspace reasoning. [Witness and replay](../../experiments/quantum_jit_next_20261205/cnot/RESULTS.md). Place this immediately after the quotient bound as the mathematical reason to explore interactions, rather than implying projections close every gap.

**Causal/topology additions:** exact complete GL5 census, zero violations. On path BFJ+F29 12,274 tight→14,576 causal; cycle 65,773→81,063. Separate oriented cut-rank path result 12,274→18,032 and gap 81,293,782→47,651,472. These are separate augmentations; combined not tested in source runs. [Causal full census](../../experiments/quantum_obligations_20261205/RESULTS.md), [cut rank](../../experiments/quantum_cut_ranks_20261205/RESULTS.md). The AlphaBound path-crossing augmentation below is separate from the causal topology test; no combined causal/crossing count exists.

## Cheap structural hierarchy: temporary holders and two-surplus histories (AlphaBound)
The imported [editable mathematical supplement](../math/paper1a_cnot/manuscript.md) and [proof-bearing evidence](../../experiments/alphabound_papers_20261205/RESULTS.md) add a complementary family of necessary conditions, not another instance of the projection census. Count one mandatory final write for each changed row; classify all remaining writes as temporary workspace. One surplus implies one changed two-write host; saturated missing-control count forces a pairing of hosts and temporaries; general two-surplus cases partition into one host written three times, two changed hosts written twice, one unchanged host written twice, or smaller surplus. For every candidate history, required XOR control labels must be available on other rows. Relaxing lifetimes is safe: reject all necessary-condition histories to raise the lower bound. Arbitrary-width proof, finite implementation supports up to six wires. [One-holder proof](../../experiments/alphabound_residual_20261205/RESULTS.md), [saturation proof](../../experiments/alphabound_temporal_20261205/RESULTS.md), [two-surplus proof](../../experiments/alphabound_papers_20261205/HISTORIES.md).

| Cumulative cheap structural portfolio | Tight GL5 | Increment |
|---|---:|---:|
| BFJ + F29 | 3,300,218 | — |
| + temporary holder | 3,677,893 | 377,675 |
| + saturated pairing | 4,939,753 | 1,261,860 |
| + general two-surplus | **6,129,653 (61.30%)** | 1,189,900 |

Final GL4 19,595/20,160. Exact BFS populations and exhaustive reference/factored predicate equivalence; bounded SMT checks on two actual witnesses are supporting evidence, not the arbitrary-width proof. Pairing plus two-surplus recovers 2,167,580/2,258,310 of the one-holder one-move-backup gain and 284,180 outside it. Do not add 61.30% and 86.47%: they are different portfolios over the same group, intersections with full hyperplane portfolio unmeasured. The new cheap hierarchy is scientifically useful because it avoids needing a high-fidelity pattern database and explicitly constrains global compatibility. It is NOT a proof it closes the 10-vs-8 witness, or an automated learning result. [Census](../../experiments/alphabound_papers_20261205/census.jsonl), [predicate audit](../../experiments/alphabound_papers_20261205/factored-audit.jsonl), [SMT](../../experiments/alphabound_papers_20261205/soundness.json).

**Same 773 six-wire repairs:** BFJ 4,548,646 → F29 1,024,045 → temporary holder 526,636 → pairing 389,487 → two-surplus 265,875 nodes, identical circuit digest. Frontier-only lookahead 290,809 nodes and loses runtime; original two-write implementation also slower. Factored cached version: wall 69.87 vs74.15ms forward, 69.67 vs71.65ms reverse (two-surplus vs pairing), native 46.97 vs50.68 /47.02 vs49.82ms. Timing warmup excluded, source host/workload specific. Link [factored data](../../experiments/alphabound_papers_20261205/factored-repair.jsonl) and [report](../../experiments/alphabound_papers_20261205/RESULTS.md). These are not the separate n7 PDB panel below.

**Line-constrained CNOTs:** exact crossing costs tighten 51,802/9,999,360 vs 18,032 for rank/BFJ/F29 (+33,770); rank alone 10,397. All bipartition rank cover collapses to prefix rank sum on a path (149,990,400 GL5 checks), [proof](../../experiments/alphabound_papers_20261205/CUT_COVER.md). Cold and disjoint panels each 12 fresh targets per width, n5..8: quotient slower at every width, even with equal caching and arm orders; identical-target warm replay faster. [Actual raw timing](../../experiments/alphabound_papers_20261205/line-cache.jsonl). No hard dense path speed claim or SWAP routing implication.

## Matched practical performance, honest cold vs warm
| Study / width | Nodes before→after | Search time before→after | Setup / limitation |
|---|---:|---:|---|
| Original cached six-wire F29 repair | 4,548,646→1,024,045 | .344→.085s | identical 773 circuits |
| Quantum easy six-wire coordinate rank4 (128 roots) | 10,668→3,357 | .000759→.006565s | 1.074s setup; already coordinate-only, max30 lookups; slowdown |
| Paper1 n6 orbit k4 (48 roots) | 214,760→39,425 | .0410→.0124s | .0381s setup |
| Paper1 n6 orbit k5 | 214,760→2,805 | .0373→.00135s | 1.9642s setup |
| Paper1 n7 orbit k4 | 13,573,258→7,374,437 | 1.9314→1.5254s | .3134s setup; 47→48 certified |
| Paper1 n7 orbit k5 | 13,573,258→186,403 | 1.8168→.0694s | 70.6867s setup; 47→48 certified |
| Paper1 n8 orbit k4 | 88,397,048→76,227,061 | 18.3734→26.6548s | 2.0939s setup; 34→36 certified; 12 unresolved |

These are source-reported search-time sums, not necessarily serial wall; do not combine heterogeneous panels or architectures. n7 orbit k5 72.8× fewer nodes, 26.2× warm aggregate time; cold setup plus search sum ~70.76s vs 1.82s, so no cold win. Illustrative additive amortization at identical workload mix and stationary cost: setup / (1.8168−.0694) ≈ 40.45 repeated 48-root panels (break-even ≥41 panels, ~1968 roots), not measured deployment throughput; baseline and new solver certify different numbers, and concurrency makes this a proxy. K5 table 154,159,104 one-byte slots plus BFS queue/index/lookup storage; memory not just table bytes. k4 n8 11,798,544 slots vs 2³² raw slots, not 364× end-to-end memory claim. Independent symmetry census checks, 1536 circuits replayed. No strongest published SAT comparison: bounded retrospective SAT queries timed out. [All conditions and raw timing](../../experiments/paper1_obligation_discovery_20261205/RESULTS.md). Preserve the quantum easy-width slowdown and stronger public baseline rather than use only positive node metrics.

## Compiler-aware construction, owner Paper 1A
- Compile-before-select 6.2× neural decisions within neural portfolio; public PyZX better quality and wall. Original [locked evidence](SELECTED_EVIDENCE.md).
- Exact immutable-chunk scheduler 1.99× historical live speedup with 24 exact finalists; constrained objective only. New [packed rank-one prep](../../experiments/paper1_shared_evidence_prep_20261205/RESULTS.md) 1.90×/1.89× at128/256; exact whole portfolio equality. Shared transition cache fails due low reuse; prior 38% proxy benefit not wall advantage.
- Hardware Pareto and EPFL evidence from [discovery round](DISCOVERY_ROUND_20261205.md) motivates stronger downstream objective; raw ranking misses front, topology-aware KMS dominates neural on line, no neural superiority.
- [3027713 projection-guided construction](../../experiments/paper1_projection_construction_20261205/LAUNCH.md), [3027709 solver-feedback EPFL construction](../../experiments/paper1_compiler_constructive_20261205/STATUS.md): last recorded queued. At import Trillium SSH authentication denied; no newly verified outcome. Do not decide broader classical logic-synthesis claim until result retrieval.

## Stochastic-continuation contrast (F30, inherited evidence)
[Portfolio handoff](../../handoffs/portfolio_20261205/PAPER_1A.md) · [primary SAT report](../../experiments/selection_sat_transfer/README.md). Across 56 formulas, 38 strict raw-rank reversals after 1,024 flips; 13 reached satisfaction. For those **selected** pairs, same assignments and 64 fresh shared continuation seeds: formerly winning worse start 97/832 (11.66%), initially better raw minimum 131/832 (15.75%); 4 formulas favor worse, 9 better, paired unique outcomes 73 vs107. Formula89 reverses from one lucky run to12/64 vs28/64; formula87 genuinely favors worse,10/64 vs2/64. This contrasts deterministic finishing (actual final score under fixed compiler) with stochastic single-continuation luck; no inference that all SAT starts or all stochastic finishers are worse. Keep negative evidence with selection, not a new proof or standalone SAT paper. [Fresh seed data](../../experiments/selection_sat_transfer/confirmation.json.gz), [controls](../../experiments/selection_sat_transfer/controls.json.gz), [audit](../../experiments/selection_sat_transfer/audit.json).

## Manuscript consequences
Potential spine: exact synthesis mathematical bounds → limitation of independently relaxed projections → practical symmetry-compressed quotient search and cheap obligations → verified downstream compiler construction and preparation. The relative weight of the latter depends on actual held-out EPFL/CNOT jobs and all measured structural bounds; don't force three stories into one paper. F32, path/graph SWAP anticipation and JIT characterization are strictly Paper 1B, including historical routing material (the checkpoint PDF is unchanged). GF32/g-XOR classical lower bounds remain separately owned by provisional Paper 3. No complete new manuscript claimed yet.
