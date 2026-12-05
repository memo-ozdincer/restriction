# Paper 1A — unified quantum synthesis evidence
**Status:** quantum import complete at `21e03b13`; math supplement pending. This is the active synthesis evidence reconciliation, not a revised PDF. [Source handoff](../paper1_quantum_handoff/SYNTHESIS_1A.md) · [Paper 1A discovery round](DISCOVERY_ROUND_20261205.md) · [ownership map](PAPER_CONTAINER_ROUTING.md). The original checkpoint remains frozen and the new paper will not count F32 routing as a contribution.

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

**Causal/topology additions:** exact complete GL5 census, zero violations. On path BFJ+F29 12,274 tight→14,576 causal; cycle 65,773→81,063. Separate oriented cut-rank path result 12,274→18,032 and gap 81,293,782→47,651,472. These are separate augmentations; combined not tested in source runs. [Causal full census](../../experiments/quantum_obligations_20261205/RESULTS.md), [cut rank](../../experiments/quantum_cut_ranks_20261205/RESULTS.md). Math temporary-holder and line crossing proofs will be integrated here without inventing combined tightness.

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

## Manuscript consequences
Potential spine: exact synthesis mathematical bounds → limitation of independently relaxed projections → practical symmetry-compressed quotient search and cheap obligations → verified downstream compiler construction and preparation. The relative weight of the latter depends on actual held-out EPFL/CNOT jobs and incoming math evidence; don't force three stories into one paper. F32, path/graph SWAP anticipation and JIT characterization are strictly Paper 1B, including historical routing material (the checkpoint PDF is unchanged). GF32/g-XOR classical lower bounds remain separately owned by provisional Paper 3. No complete new manuscript claimed yet.
