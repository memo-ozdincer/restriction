# Consequence: actual AlphaCNOT local competence does not produce superior global circuit search

Both global-consequence hypotheses failed their prospectively registered gates. No novel optimizer claim.

## 1. Semantics-preserving local rewrite atop strong native global circuit

Prior fixed 8-block scheduler overhead exceeded direct vector circuit size on every n32/n64 root. Start from those actual exact direct-vector circuits and search commutation-exposed windows (≤8 wires; max span64), avoiding a new global schedule.

| Width | Candidate windows across 32 roots | Learned strict local advantage vs incumbent and classical | Classical gate-saving sum | Combined learned/classical gate-saving sum | Extra learned opportunity / original gates |
|---|---:|---:|---:|---:|---:|
|16|100|25|93|145|52/3136 (1.66%)|
|32|234|37|129|176|47/10511 (0.45%)|
|64|319|24|88|144|56/35722 (0.16%)|

Disjoint gate indices can overlap commutation spans: these sums are **optimistic opportunities, not simultaneous verified global savings**. Every local replacement exact on all256 Boolean inputs. Four fixed algebraic frames both AlphaCNOT and classical PMH/vector; native exact BFS support≤4. Total653 windows,32726 logical calls,19865 unique. 60/96 roots have some extra learned saving; combined155/49369 gates (0.31%) misses 1% gate.

Raw n64 root31: complete 4×4 CNOT rectangle (every control applied to each target), incumbent16 gates, matched local vector/PMH15, frozen AlphaCNOT10. The learned operation computes shared parity in temporary wires, uses it across targets and uncomputes. Real nontrivial algebraic behavior, but known PMH/common-subexpression methods precede it. Largest n16 root31 window26→14 with classical24, heavily involving charged permutations. See local_gate.json for immutable raw replacement sequences.

## 2. Counterfactual terminal closure at internal states of verified paths

Identical starting incumbent: minimum of both released mixed/informed 50-frame, source-style MCTS and direct vector per root, all100 author Gold8 matrices. Mean18.46 gates, stronger than previous mixed-only18.78. Exact fixed identity endpoint, no free permutations. Search only uses legal transformations and complete certified cost, never exact shortest-distance labels.

| Arm | Final mean gates | Strict improvement over incumbent | Improve ≥2 | Logical neural calls | Unique calls | Sum per-root process wall seconds |
|---|---:|---:|---:|---:|---:|---:|
|Path-closure search|18.12|31/100|3|1,418,463|651,214|24.84|
|Ordinary additional algebraic frame portfolio|17.72|62/100|11|2,000,000|1,997,925|65.89|
|Webster-style bounded weighted A*|18.46|0/100|0|0|0|15.30|

A* r=3,6.5,10,20,200k successor cap each, all legal actions and admissible max(wrong rows,wrong columns); rank(M-I)≤each nonzero row/column count, so redundant.80M generations,1,428,800 expansions,42,821,221 insertions. Fixed identity adaptation and cap are not exact reproduction of permutation-relaxed [published Webster heuristic](https://quantum-journal.org/papers/q-2026-09-21-2212/). No optimality proofs at cap. Stronger actual ordinary learned frame portfolio defeats intervention.

Closure better than full portfolio only7, worse40; median gain0.55 roots exhaust qualifying queue before 20k calls. Recompute ordinary portfolio at **exact same per-root actual logical call budget as closure**, using recorded wave-major completion order: mean17.78,57/100 improve, versus closure18.12,31/100; closure better8,worse36. Process wall aggregate concurrent times, not same-wall claim; classical cheaper. Scheduler entire10s, runner elapsed1.397s (100 processes); compilation/staging not included.

Every 7,211 solved closure candidate and1,174 solved portfolio candidate independently verified all256 assignments. All prefixes reconstructed to exact recorded residual.3,701 complete-path expansions;143,613 closures fail incumbent length bound,1,482 cycles,6,236 budget cutoffs. Improvement deviations throughout paths (depth0..15), only3 of34 at depth0. Nevertheless55 roots hit neighborhood exhaustion. Retain specific shorter circuits, cull path-local search as superior optimizer. No prospective expansion.

## Provenance

Actual released mixed AlphaCNOT source d7107c5b3aee45b0d807260dca3f27dcb3b9a6a3; checkpoint SHA256 0941c3a628670052c86153906c75f21bf1f8c65656c64a76a6d1029320d6a082, exact numeric policy arrays exported safe NPZ with restricted loader. Source hashes match remote. Job3012460 def-zhijing debug, tri0003 192 CPUs, COMPLETED exit0:0,10s; remote /scratch/memoozd/rrl/consequence-cnot-closure-20261203/. All100 raw gzip matched individual RAW_SHA256SUMS; audit.py/audit.json. Local smoke root0 17→17 all arms not included. No training or SOTA claim.

### Anytime-efficiency audit (no new search)
Equal unique input forward-row budget (whole actual batch charged before completion) also favors ordinary portfolio overall:

| Unique rows/root | Closure mean | Portfolio mean | Closure strict wins | Portfolio strict wins |
|---:|---:|---:|---:|---:|
|1000|18.46|18.46|0|0|
|2000|18.45|18.42|1|4|
|4000|18.29|18.16|16|29|
|8000|18.12|17.91|31|47|
|16000|18.12|17.76|31|60|
|20000|18.12|17.72|31|62|

At each root's actual closure final unique-row cap, matched portfolio mean17.95,44/100 improve vs closure18.12,31/100; closure better16,worse28. Every unique-row total independently reconstructed from actual cached states and all raw paths; no wall-time conclusion from this proxy. Per-wave timestamps absent, so actual equal-wall curves unavailable. No hidden efficiency win at measured unique-work budgets. See anytime.py/json.
