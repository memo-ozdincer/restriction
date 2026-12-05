# Paper 1 follow-up: projected mathematical evidence + higher-fidelity exact search

**Positive with qualified scope:** machine-enumerated projection/symmetry grammar raises complete GL5 tightness from original combined 33.0043% to 86.4712%, no violations, with explicit structural proof. Exact orbit compression makes much larger projected tables affordable, and several public n7/n8 roots become certified within same-engine caps. Stronger n7 K5 table sharply accelerates warm exact solving, but cold setup is large. **This is proof-bearing symbolic enumeration of an explicitly constructed grammar, not learned AlphaBound**, and generic pattern databases and symmetry quotienting are established. No novelty priority claim, no broad claim of beating SOTA exact SAT/BFJ, no all-width practical guarantee.

## 1. Mandatory-write obligations: a meaningful negative boundary

The static multiplicity relaxation adds just 57 GL4 and 7,125 GL5 newly tight cases. Temporal one-write ordering, inverse orientation, and their combination don't improve it further on either complete population; 0 violations. GL5 3,307,343/9,999,360 =33.0755%, rather than ≥38%. Fails 5pp gate. The actual temporal model is a necessary-event relaxation, not exact synthesis. Explicit depth-2 temporary-form production and coupled row/column resource constraints remain unimplemented, not ruled out.

## 2. Exact mathematical projected potentials

| Bound (all GL5) | Tight count | Violations |
|---|---:|---:|
| Original BFJ+MC | 3,300,218 | 0 |
| + multiplicity and temporal | 3,307,343 | 0 |
| Coordinate codim1, direct | 6,298,991 | 0 |
| Coordinate codim1, max over transpose | 7,445,411 | 0 |
| Coordinate codim1, all symmetries | 8,133,116 | 0 |
| Coordinate codim1 + original, all symmetries | 8,195,888 | 0 |
| All linear kernel lines, direct | 7,894,241 | 0 |
| All kernel lines, transpose max | 8,607,696 | 0 |
| All kernel lines + original | **8,646,568** | **0** |

Proof: apply each CNOT to full rank rectangular quotient. Row sequences project under the same action; exact quotient distance cannot exceed full distance. Arbitrary projection rank n−1 has relation kernel line, one isomorphism family per Hamming weight of that line. Hence n tables cover all kernel lines, not individual full matrix distances. Max all linear rank-k projections defines two-sided 1-Lipschitz potential F_k with F_k(I)=0, inversion-symmetric. Max with transpose retains it. See THEORY.md for all-n algebra and proof. Specific implementation finite n,k. Generic PDB theorem and orbit quotienting are predecessors; tested CNOT potential and compression are specific consequences.

Automated grammar search enumerates all 60 GL4 and 124 GL5 nonempty kernel-support-group combinations × four orientation families, with pure and combined-baseline forms. Python checker verifies GF2 distributivity in symbolic polynomial normal form, audits all typed proof objects, and ranks combinations using training only under each table budget. Rules are explicit trusted lemmas proved in THEORY.md. This is a small domain-specific proof-language checker, **not** general SMT or foundational formalization. Cost-partition grammar alternatives tested separately below.

Split by rank(M^j−I), j1..4 and deterministic hash, invariant under permutation-conjugation, full conjugation, inversion and transpose. GL5 train9,550,170/test449,190 (skewed group sizes); GL4 train12,720/test7,440. This is disjoint class selection for template subset ranking, not genuinely unseen broad research family because prior aggregate full-census results motivated the grammar.

| GL5 table budget | Train-selected support sizes | Orientations | Train tight rate | Heldout tight rate |
|---:|---|---|---:|---:|
| old baseline | — | — | 32.6854% | 39.7838% |
| 1 | {2} | all four | 82.7589% | 88.7086% |
| 2 | {1,2} | all four | 86.2083% | **90.3515%** |
| 3 | {1,2,3} | all four | 86.2862% | 90.3515% |
| 4 | {1,2,3,4} | all four | 86.2887% | 90.3515% |
| 5 | {1,2,3,4,5} | direct+transpose | 86.2887% | 90.3515% |

All **184 candidate templates** across two widths record both pure and baseline-combined certificate. Complete exact census (0 violations including all train/test), all proof trees in proof_grammar.json. One table (weight2) nearly reaches full five-table coverage; two tables nearly close remaining difference. Useful structural budget discovery but no trained-method comparison.

Cost-partition proof grammar assigns complementary per-gate binary costs by target side, control side, cut crossing, or directed crossing, takes exact 0-1 BFS in separate projections, and adds distances across complementary costs. All GL4 and fixed 1-in-10 GL5 enumeration sample (999,936 maps). **No stronger case than coordinate codim1 baseline**; all valid, zero violations. Did not run full GL5 cost-partition after failed screen. Does not reject more expressive partitions.

## 3. Exact projection symmetry compression

A rank-k coordinate quotient starts with k unit basis rows and n−k zero rows. Simultaneously permute unit rows/columns, and independently permute zero-start rows. Both are graph automorphisms fixing starting state. Canonicalize head k×k binary matrix under conjugation, tail multiset under head stabilizer and tail row sorting. BFS in exact quotient graph lifts to real paths of same length because automorphism carries representative adjacency to corresponding orbit members. No free full-circuit wire permutations: symmetry only an exact quotient-distance lookup. Accelerated version enumerates head orbits directly rather than every head/permutation pair.

| n,k | Raw rectangular slots | Symmetry table slots | Valid orbit count | Build seconds Trillium |
|---|---:|---:|---:|---:|
| 6,4 | 16,777,216 | 413,984 | 291,206 | .0381 |
| 7,4 | 268,435,456 | 2,483,904 | 1,957,022 | .3134 |
| 8,4 | 4,294,967,296 | **11,798,544** | 9,842,366 | **2.0939** |
| 6,5 | 1,073,741,824 | 9,342,976 | 5,307,069 | 1.9642 |
| 7,5 | 34,359,738,368 | 154,159,104 | 114,405,103 | 70.6867 |

Table slots one byte each, **not total memory**: orbit BFS queue (4 bytes/orbit, retained in measured code), head mapping/transform, stabilizers, tails and tail permutation LUTs add memory. K5 head mapping uses 134MB uint32 IDs +33MB uint8 labels. Radius BFS and per-worker negative caches also charged. n8/k4 slot compression ~364×, actual total memory factor smaller; no raw n8 full-table execution attempted.

Two independent orbit-canonicalization implementations agree on every projected state for n4/k3 (2,520), n5/k4 (624,960), n6/k4 (13,124,160) versus uncompressed exact BFS; all 0 mismatches. Cross-implementation check covers all valid orbit representatives n7/k4 (1,957,022) and n8/k4 (9,842,366), 0 mismatches. Second implementation validates orbit-stabilizer weighted population count equals exact full-rank rectangular count for every table, including K5. This establishes implementation consistency and completeness of finite orbit accounting, not arbitrary-width runtime.

## 4. Exact synthesis comparison n6–8

144 immutable roots: 36 public CNOTRL benchmarks each width6,7,8 (Rare, Medium, Overcooked indices12..23), plus12 synthetic each. Root provenance hashes and verified upper paths in roots.json. Shared upper bound best of 48 PyZX framed/oriented drafts, or original generating path for synthetic if cheaper. All arms same exact IDA/radius4/negative transposition engine, no history-dependent pruning, 5M cumulative nodes or8s per-root, same tie order. BFJ+MC baseline reproduces exact GL4/5 old counts; projection direct+transpose only (not full arbitrary kernel families). Four arms: 0 BFJ+MC;1 PDB alone;2 combined;3 combined+temporal. Job threads share node, per-arm sum times not wall deployment measurements. Exact IDA proof: lower increments only after admissible bound or exhaustive depth threshold; radius ball stores all distances ≤4; negative cache only from completed subtree, budget monotonic; returned path gives upper, matching lower after all shorter thresholds exhausted. Censored intervals retained. **1536 final circuits independently replayed** across all jobs; all complete paired optima agree. Exact lower proof rests on transparent algorithm and mathematical bounds, not separately emitted SAT proof objects.

| Width / PDB | Baseline cert | Combined cert | Baseline nodes | Combined nodes | Baseline search-sum s | Combined search-sum s | PDB setup s |
|---|---:|---:|---:|---:|---:|---:|---:|
| 6 / raw k4 | 48/48 | 48/48 | 214,760 | 39,425 | .0359 | .0101 | .4061 |
| 7 / raw k3 | 47/48 | 47/48 | 13,573,258 | 13,305,295 | 1.8108 | 1.9562 | .0577 |
| 8 / raw k3 | 34/48 | 34/48 | 88,397,048 | 87,962,096 | 18.9270 | 21.7593 | .7295 |
| 6 / orbit k4 | 48/48 | 48/48 | 214,760 | 39,425 | .0410 | .0124 | .0381 |
| 7 / orbit k4 | 47/48 | **48/48** | 13,573,258 | 7,374,437 | 1.9314 | 1.5254 | .3134 |
| 8 / orbit k4 | 34/48 | **36/48** | 88,397,048 | 76,227,061 | 18.3734 | 26.6548 | 2.0939 |
| 6 / orbit k5 | 48/48 | 48/48 | 214,760 | **2,805** | .0373 | .00135 | 1.9642 |
| 7 / orbit k5 | 47/48 | **48/48** | 13,573,258 | **186,403** | 1.8168 | **.0694** | 70.6867 |

n6/k5 warm cumulative node reduction76.6×, search time-sum27.7×; n7/k5 warm node reduction72.8× and time-sum26.2×, but paired common certified-root geometric mean time8.54×; cold70.7s dominates. Projection alone k5 sometimes faster than combined, all variants preserved. Strongest n8/k4 produces two more certifications but aggregate search time increases, 12/48 unresolved. Combined k4 n8 paired common certified roots geometric mean2.40× nodes,1.76× time; conditioned figures don't imply population end-to-end superiority. Temporal added almost no pruning and often slowed. Setup and cached deployment amortization require workload size assumptions.

Three concrete new exact witnesses vs same-engine caps:
- 7-Overcooked-19: baseline [15,18], 5M cap; orbit k4 optimum15 at4,222,637 nodes; k5 much faster.
- 8-Medium-15: baseline [15,19], cap; orbit k4 optimum16,4,312,513 nodes.
- 8-Overcooked-18: baseline [15,20], cap; orbit k4 optimum16,4,235,798 nodes.
All witness paths in raw JSONL. New certifications for OUR REGISTERED PANEL, not claimed publicly unsolved. Independent retrospective SAT check on these three roots used bounded row-transition CNF and two actual engines (CaDiCaL195 and Glucose42). All12 queries at optimum−1/optimum timed out at20s each on local Mac; three trivial SAT controls and two UNSAT controls pass. Not full SOTA comparison, not matched hardware, no independent SAT UNSAT proof for hard cases. Cannot infer published best solver timeout.

## 5. Resources and next questions

Local census uses clang++ C++17 O3, Apple CPU; seconds from raw JSONL, exact population regenerated in memory (10,019,520 maps), no giant tables written. Original CNOTRL sources /tmp/cnotrl-research, hashes and values in roots.json, all upper paths verified. Local Python-sat uv dynamic env default interpreter segfault; explicit Python3.12 resolved. No training. Trillium CPU def-zhijing jobs 3027633 (17s),3027654(21s),3027661(79s): total117s ×192=6.24 core-hours, three sequential allocations all completed. C++ direct compile, no Python dependency remote; no remote environment creation. Remote source/output digests matched local; scheduler and scripts tracked. No model/credential artifacts; base commit recorded; no unclosed jobs.

≥5pp mathematical gate passes for projection grammar, not obligation relaxation. All-n proof is a transition homomorphism and quotient isomorphism plus finite typed proof checker, not automatically discovered general mathematical theorem with unknown rule language. Remaining frontier: learned discovery versus explicit enumeration, more expressive resource obligations, high-fidelity affordable n8 quotient, large many-query exact workload amortization, external strongest solver. Preserve specific mathematical/algorithmic evidence, not proof of AlphaBound learning or submission readiness.
