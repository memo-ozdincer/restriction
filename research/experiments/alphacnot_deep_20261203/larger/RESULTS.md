# Ordinary algebraic portfolios beat source-style MCTS on actual Gold6–8

[Registered plan](PLAN.md), all artifacts under this directory, per-width summary/raw circuit and PMH controls. Actual public networks (all-to-all identity, both mixed/informed, 9 hidden layers width256) and actual author Gold100 each width. Independent source-style Gumbel MCTS50 with current validation reward; informed historical reward discrepancy documented in DECISIONS.md. Original author describes stronger benchmark performance than PMH; our reproduced baseline is an independent JAX/mctx implementation with fixed paired RNG, not official exact published numbers. Every constructed circuit verified all 64/128/256 Boolean inputs; no optimality oracle at n≥6. Gate counts are verified upper bounds ONLY, not exact optimum. No training or GPU.

Fixed random50 different algebraic orientations (wire conjugation plus one of identity/inverse/transpose/inverse-transpose); greedy learned solver in each; translate back, select shortest *valid* artifact. Candidate frame list fixed before outcome and shared across both models. Qiskit2.6.2 `synth_cnot_count_full_pmh` section_size=None official [PMH baseline](https://quantum.cloud.ibm.com/docs/en/api/qiskit/release-notes/1.2), apply identical 50 transformations and independently verify each. PMH much cheaper CPU, equal candidate count not wall time.

| Width | Model | Native greedy | Source MCTS50 | 4-frame greedy | 16-frame greedy | 50-frame greedy | PMH single / 50-frame |
|---:|---|---:|---:|---:|---:|---:|---:|
|6|mixed|11.60|11.49|11.05|10.80|10.71|16.43/12.06|
|6|informed|12.18|12.06|11.20|10.94|10.77|16.43/12.06|
|7|mixed|16.42|16.13|15.27|14.67|14.31|23.22/17.29|
|7|informed|18.35|16.68|15.61|14.86|14.49|23.22/17.29|
|8|mixed|26.61|22.71|20.66|19.44|18.78|30.62/22.93|
|8|informed|32.30|23.86|21.09|19.74|18.92|30.62/22.93|

On Gold8 mixed, 50-frame greedy is better on93, equal4, worse3 matrices; informed95 better,5 equal. All100 solve under MCTS and 50-frame portfolio. Nominal logical policy calls mixed111353 vs MCTS policy+value head-pair calls115821 (actual exact count in summary), informed111096 vs121686. Greedy portfolio only uses policy head, cached unique states also recorded; source MCTS charges value and policy, not equal runtime assertion. Strong practical result, no SOTA claim beyond these baseline panels.

Eight-wire matched diversity cull: 50 wire conjugations using same permutation list (ignore algebraic kind) mean18.94 mixed,19.26 informed. Native T2/T4 with EXACT per-root logical policy evaluation budget matching original 50-frame greedy portfolio, all completed artifacts verified, incomplete counted: mixed20.61/21.58, informed20.25/21.62. Thus generic temperature is weaker in this actual panel, while wire relabeling accounts for most algebraic benefit. This is consistent with representation bias, not proof of new learning mechanism. [Equivariant RL Clifford paper](https://arxiv.org/abs/2605.10910) explicitly uses inverse trick and qubit-equivariance, so ordinary orientation search is not unprecedented. **Retain practical baseline for AlphaCNOT, not novel method claim**. Width6–8 CPU ~9.6/14.5/24.7s in parallel local, PMH ~.4–.6s per width. Further actual paper comparator needs objective-matched and timing-controlled baseline; no GPU needed for this diagnostic.

## Exact postprocessing control
Apply identical loop erasure and commuting identical-CNOT pair cancellation to all valid circuits, then independently verify. Width6/7 means unchanged; width8 MCTS mixed 22.59 and informed 23.24, portfolio remains 18.78/18.92, pair counts unchanged. The advantage does not reduce to removable loops. See postprocess.py/json (first run had a list-indexing TypeError, corrected before successful execution). Raw examples: mixed Gold96 30→19 gates; informed Gold56 67→20 (reward mismatch caveat).
