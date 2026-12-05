# New Math / AlphaBound — evidence handoff
2026-12-05. Independent research workspace for automated discovery of search-reducing mathematics. This document indexes observations, not a ranking of research hypotheses or a launch queue. Inherited strategic judgments are historical context; consult source results directly.

## December 5 experimental results

[Classical circuit complexity, token swapping, sorting networks and the twenty-code sweep](../experiments/classical_refutations_20261205/RESULTS.md).

[Residual CNOT census and solver tests, routing topology classification, code-shell certificates and burnt-pancake synthesis](../experiments/alphabound_residual_20261205/RESULTS.md).

[Symbolic GL4 rule discovery and its explicit GL5 counterexample](../experiments/alphabound_guard_20261205/RESULTS.md).

[Saturated missing-control pairing: proof, full GL5 overlap and measured repair costs](../experiments/alphabound_temporal_20261205/RESULTS.md).

## Mathematical discoveries (start here)

| Evidence | Measured or proved result | Source |
|---|---|---|
| F29 missing-control bound | Unit-cost ancilla-free CNOT lower bound r+ceil(d/2); combined with literal BFJ, 15,844/20,160 GL4 optima and 3,300,218/9,999,360 GL5 optima, +2,160 and +924,180 respectively. Six-wire exact repair 4,548,646→1,024,045 expansions, ~0.344→0.085s, identical 773 circuits. | [Proof and implementation](../experiments/selection_safe_prune/README.md), [GL5 full census](../experiments/paper1_gl5_bounds_20261203/RESULTS.md) |
| F32 routing | Fixed-order line routing: just-in-time optimality for ≤4 wires; at 5 wires explicit 3 vs 4 swap counterexample. Four-wire projection on 10-wire adder certifies 21 swaps, 713,309→810 expansions, 3.77→0.12s; optimized integral control 4,363 expansions. At 28 wires lower bound65, feasible ordered route332. | [Proof, search and controls](../experiments/consequence_routing/README.md) |
| F33 constant-weight code | A(31,8,6), 159 incumbent words, 148 protected. Preserving all but at most two of these cannot yield 160; all 148 singleton and 10,878 pair releases checked. Pair replacement accesses a 94,016-state neutral component; 14 further components total 211,756; no 160-word construction found. | [Obstruction](../experiments/consequence_codes/README.md), [departure census](../experiments/open_code_departure/README.md) |
| F33 sorting | 65/95 legal retimings recover published 159-comparator 28-wire size. All successes binary-input verified; remaining 30 independently SAT checked. No 158-comparator construction within tested family. | [Timing census](../experiments/open_sort_retime/README.md), [fixed-prefix experiment](../experiments/open_sort_departure/README.md) |
| F33 Sokoban | Four-box local obstruction; first certified deadlock detected 80 legal pushes before best endpoint. Removing any one certificate box permits the relaxed pocket to finish. 0/10,043 starting boards contain exact pocket; every fresh seed recreates it on OTS641. | [Proof and replay](../experiments/open_game_departure/README.md) |
| F02 continuous recurrence | Exact rational certificate: trained 22-parameter NAND network correct forever at each node by 15+5D under bounded disturbance. 11/63 trained policies certified across widths2/4/8/32. Two learned adders certified all finite mixed words with ≤2 consecutive propagate tags, native entry tick48; wrong invariant regions coexist with certified native execution. | [NAND proof](../experiments/noise_nand_timing_certificate/CERTIFICATE.md), [certificate census](../experiments/paper2_automated_certification_20261203/RESULTS.md), [adder induction](../experiments/paper2_relational_trace_20261203/RESULTS.md), [wrong invariant regions](../experiments/paper2_native_transient_induction_20261203/RESULTS.md) |

Quantum and code-specific research are separate worker threads; their mathematical evidence is reusable here, not duplicate ownership. The bounds above were derived manually; no learner has yet been shown to discover comparable new mathematics.

## Search and discovery observations

| Evidence | Measured outcome | Source |
|---|---|---|
| F28 compiler selection | Eight drafts compiled before selection: 18.26 gates,17,982 logical calls; 50 raw-selected drafts:18.31 gates,111,379 calls; 35/100 rank inversions. Public PyZX50-top8 later 18.02 gates and faster. | [Experiment](../experiments/consequence_circuit/README.md), [public compiler parity](../experiments/paper1_compiler_parity_20261203/RESULTS.md) |
| F34 certified selection | Three 64-wire maps:3,294→1,087 logical steps, all24 finalists preserved under stated raw ranking. | [Applications](../experiments/selection_applications/README.md) |
| F30 continuation stability | 13 selected SAT starts:97/832 fresh successes versus131/832 for raw favorites; TSP first-move race wins8, loses13/128. | [SAT](../experiments/selection_sat_transfer/README.md), [TSP](../experiments/selection_racing_tours/README.md) |
| Learned departure | Small 40-word code: learned intervention hits known optimum1,121/6,144 vs34 uniform departure and0 ordinary greedy; classical symmetry makes this small target easy. | [Root policy](../experiments/departure_root_policy/README.md), [recovery](../experiments/departure_recovery/README.md) |
| F21 auxiliary reward reversal | 14.18M vs7.51M positive outcomes; actual target accuracy4/64 vs57/64. | [Original registry evidence](../frontier/FINDINGS.md) |
| F23 Lean repeats | Unsolved C1 literal rejected repeats19.12%; retrospective pass@32 unchanged. | [Original registry evidence](../frontier/FINDINGS.md) |
| F25 supplied invariant | 27/128 linked nonzero successes versus0 bare/irrelevant. The invariant was authored, not autonomously discovered. | [Original report](../REPAIRED_LIBRARY_RESULT_2026-11-19.md) |
| F38 optimizer access | Zero-current-gradient replay: rare q1.10→10.10%, broad92.28→63.56%, eight newly greedy verified solutions. Later coast harvest loses to ordinary and other proposal policies. | [Replay](../experiments/frontier_tac_optimizer_replay_20261203/RESULTS.md), [harvest comparison](../experiments/frontier_overcook_20261203/RESULTS.md) |

## Source map

- [All 49 findings and original sources](../frontier/FINDINGS.md) / [machine-readable registry](../frontier/findings.json)
- [Full mathematical construction evidence and limitations](../OPEN_PROBLEM_CONTRIBUTION_2026-12-03.md)
- [Exact-search implementation map](../frontier/05_certified_search.md)
- [Paper 1 evidence](../manuscripts/paper1_compile_before_select/SELECTED_EVIDENCE.md), [Paper 2 evidence](../manuscripts/paper2_certified_recurrent_execution/SELECTED_EVIDENCE.md)
- [Originality audit](../frontier/originality_audit_20261204/README.md): separate from measured results; priority remains provisional.
- [Historical discovery council](../frontier/moonshot_reorientation_20261203/discovery.md): proposals, not findings.
- [Current steering](../frontier/thread_amendments_20261204/new_math_alphabound.md), [earlier amendment](../frontier/ALPHABOUND_AMENDMENT_20261204.md), [Track II charter](../frontier/TRACK_II_CHARTER.md).

## Active discovery policy, December 5

Use reasoning-model proposals for structural, width-general theorems on the GL residual. Give the proposer both positive residual witnesses and verified counterexamples. Require an algebraic derivation or an appropriately scoped SMT proof before search-speed scoring. The original one-move target has 90,730 still-unrecovered exact states after the two-write test. Maintain the broader base-portfolio residual separately. Retire burnt-pancake tuning and small-width empirical rule enumeration as discovery tracks. The labeled constant-weight code shell is a secondary note absent a family-level result or a record consequence.

[Paper 1A, temporary row values](../manuscripts/math/paper1a_cnot/manuscript.pdf) · [Paper 1B, universal JIT routing](../manuscripts/math/paper1b_routing/manuscript.pdf) · [Proofs, matched controls and reproducibility](../experiments/alphabound_papers_20261205/RESULTS.md).

## Name

AlphaBound is an internal working name from earlier project discussions. It is not unique in ML literature: [Kearney's 2023 thesis](https://sites.ualberta.ca/~pilarski/docs/theses/Kearney_Alexandra_K_202307_PhD.pdf) and [TIDBD](https://arxiv.org/abs/1804.03334) discuss an unrelated online-learning step-size method called AlphaBound. Keep the branch name for continuity, choose a distinct public-facing title if needed. Descriptive project title: **Automated Search-Reducing Mathematics**.

## Workspace notes

Independent branch work/alphabound created from work/coding-state-exposure at 708b440f. Historical source paths remain intact; untracked checkpoints and raw logs in other worktrees are not copied. Local preflight reports missing cluster-only CUDA/Ray/Lean paths; no cluster job started.
