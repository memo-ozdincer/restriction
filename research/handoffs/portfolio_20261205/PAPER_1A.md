# Paper 1A handoff

## F30 — separating starting-point quality from continuation luck

A learned SAT assignment with a worse initial score sometimes beat a better-ranked assignment when each received one stochastic local-search continuation. Among 56 formulas, 38 exhibited a strict raw-score rank reversal at 1,024 flips; 13 reversals reached a satisfying assignment.

For those 13 selected pairs, rerun the exact same two assignments with 64 new shared continuation seeds:

| Initial assignment | Fresh solutions |
|---|---:|
| Previously winning, initially worse |97/832 (11.66%)|
| Raw minimum |131/832 (15.75%)|

Four formulas favored the previously winning assignment and nine favored the raw minimum. Paired unique outcomes: 73 versus 107. Formula89: the worse start with 59 broken clauses solved in604 flips, the stronger start (27 broken clauses) in1,032; fresh success counts12/64 versus28/64. Formula87 went the opposite way,10/64 versus2/64.

Paper connection: a deterministic compiler evaluates a draft's actual downstream completion; stochastic continuation measures a sampled outcome. The paired replay provides an empirical contrast between these two selection settings.

[Primary report and reproduction](../../experiments/selection_sat_transfer/README.md) · [Fresh-seed raw data](../../experiments/selection_sat_transfer/confirmation.json.gz) · [Control records](../../experiments/selection_sat_transfer/controls.json.gz) · [Audit](../../experiments/selection_sat_transfer/audit.json).

## New CNOT mathematics available from AlphaBound

The general two-surplus relaxation combined with pairing certifies **6,129,653/9,999,360** GL5 distances and **19,595/20,160** GL4 distances. Across the same 773 six-wire repairs, pairing / two-write / frontier-only lookahead visit 389,487 / 265,875 / 290,809 nodes, with identical circuit digest. The factored cached two-write implementation achieves 69.87 versus 74.15 ms forward, 69.67 versus 71.65 ms reverse (two-write vs pairing). All GL4/5 predicates independently checked for equivalence. Exact path-crossing projection raises tight GL5 count from 18,032 to 51,802; cold and disjoint repair timing panels are recorded in the same report.

- [General two-write results](https://github.com/memo-ozdincer/restriction/blob/441e6a40/research/experiments/alphabound_papers_20261205/RESULTS.md) · [Proof](https://github.com/memo-ozdincer/restriction/blob/441e6a40/research/experiments/alphabound_papers_20261205/HISTORIES.md) (source commit 441e6a40).
- [Saturated missing-control pairing](https://github.com/memo-ozdincer/restriction/blob/7f0b2447/research/experiments/alphabound_temporal_20261205/RESULTS.md).
- [Residual census and repair tests](https://github.com/memo-ozdincer/restriction/blob/7f0b2447/research/experiments/alphabound_residual_20261205/RESULTS.md).
- [Quantum synthesis evidence supplement](https://github.com/memo-ozdincer/restriction/blob/21e03b13/research/manuscripts/paper1_quantum_handoff/SYNTHESIS_1A.md): GL5 projection census, 10-versus-8-gate obstruction, topology bounds, repair timing.

Together these give the writers the exact source evidence for both new lower-bound mathematics and the continuation-selection contrast.
