# Prospective scheduling on isolated Trillium CPU — all three registered gates pass

**Registered design:** empirical finite correlated portfolio calibration rather than an assumed iid distribution. 64 random GL8 calibration roots; three further disjoint 64-root heldout panels. Exact same frozen neural checkpoint/public PyZX and deterministic compiler. All selection decisions frozen in LOCK.json before any heldout schedule execution.

| Wall budget (s/64 roots) | Calibration schedule | Heldout mean | Actual panel seconds | All feasible? |
|---:|---|---:|---|---|
| 0.186 | joint: pyzx-16-4 | 18.917 | 0.149/0.147/0.144 | True |
| 0.186 | restricted: pyzx-16-1 | 19.719 | 0.099/0.099/0.098 | True |
| 0.186 | pyzx: pyzx-16-4 | 18.917 | 0.149/0.147/0.144 | True |
| 0.186 | pyzx_fixed: pyzx-50-8 | 18.406 | 0.377/0.370/0.368 | False |
| 0.186 | neural_fixed: neural-8-8 | 18.552 | 0.368/0.370/0.361 | False |
| — | joint vs restricted paired wins/ties/losses | [89, 103, 0] | score gain 0.802 | **advance True** |
| 0.371 | joint: pyzx-32-8 | 18.469 | 0.288/0.282/0.279 | True |
| 0.371 | restricted: pyzx-8-8 | 19.141 | 0.198/0.197/0.197 | True |
| 0.371 | pyzx: pyzx-32-8 | 18.469 | 0.288/0.282/0.279 | True |
| 0.371 | pyzx_fixed: pyzx-50-8 | 18.406 | 0.377/0.370/0.368 | False |
| 0.371 | neural_fixed: neural-8-8 | 18.552 | 0.368/0.370/0.361 | True |
| — | joint vs restricted paired wins/ties/losses | [88, 89, 15] | score gain 0.672 | **advance True** |
| 0.743 | joint: neural-16-8 | 18.250 | 0.652/0.653/0.637 | True |
| 0.743 | restricted: neural-8-8 | 18.552 | 0.368/0.370/0.361 | True |
| 0.743 | pyzx: pyzx-50-8 | 18.406 | 0.377/0.370/0.368 | True |
| 0.743 | pyzx_fixed: pyzx-50-8 | 18.406 | 0.377/0.370/0.368 | True |
| 0.743 | neural_fixed: neural-8-8 | 18.552 | 0.368/0.370/0.361 | True |
| — | joint vs restricted paired wins/ties/losses | [48, 136, 8] | score gain 0.302 | **advance True** |

## Raw findings and scope

Calibration anchor PyZX50-top8 repeated wall: 0.371s, 0.371s, 0.411s. Unlike the shared Mac run, calibration anchor spread is now only ~10.8% relative to median. The same 90% margin rule was locked; each non-anchor schedule timed once in randomized order. Dedicated Trillium node, one pinned core, one thread, no inter-experiment process concurrency in this allocation. This is measured resource isolation, not a hard real-time guarantee.

Costs include actual proposal generation, all valid-draft exact validation, selected compilation, compiled validation, and result choice; Python imports/model load/compiler startup separate. One host, no cross-host ratios.
Setup wall 2.248s, compiler build 1.871s, initialization 0.350s. Calibration measured wall sum 23.349s; heldout sum 6.334s.

## Verification
All candidate roots, raw paths, compiler paths, validity, frame tie ordering, winners, weight/frame/source hashes saved. Independent reverse row-operation reconstruction verified counts: {'cal': 38, 'test': 21, 'raw_verified': 88785, 'raw_failed': 943, 'compiled': 30253}. No test-based scheduling or checkpoint updates. Raw and compiled schedules include repeated candidate sets with actual work repeated, not cached timing simulations.

**Decision: all three registered gates pass.** The two tighter budgets select exclusively classical PyZX schedules; the joint predictor derives zero proposer-selection benefit beyond the PyZX-only calibration there. At highest budget neural16-top8 has 0.302 gate advantage over restricted neural8-all; it improves fixed PyZX50-top8 by only 0.156 gates at ~1.7× warm wall. Thus no absolute neural Pareto superiority follows. At middle budget fixed PyZX50-top8 is slightly better quality (18.406 vs 18.469), but violates budget on one of three panels by 0.005s; this is a strict registered threshold, not a practically huge time advantage. The main consequence is prospective selection of a feasible intermediate finisher-count allocation, rather than optimize-all versus raw-winner extremes. Low-budget improvement is deterministic within common proposals (PyZX16 top4 includes raw winner), while middle-budget 88/89/15 paired wins/ties/losses is genuine schedule tradeoff.

Both the original negative Mac result and positive isolated follow-up stand; fresh roots and platform change accompany resource isolation, so this does not isolate causal host load alone. It removes the main observed timing-instability objection and establishes that finite-pool calibration can work under controlled resource conditions. No further sweep.

## Resource and archive ledger

Job 3014617 completed on tri0006 in 48 seconds (2.56 allocated CPU-hours; single application core). Earlier job 3014615 failed before scientific execution after 8 seconds (0.427 allocated CPU-hours) due to logging SIGPIPE; both logs retained. Total 2.987 allocated CPU-hours, no GPU. Remote report template retained as REMOTE_RESULTS.md; its generic shared-host language was incorrect for this dedicated run and corrected here. Original remote checksums preserved in remote_outputs.sha256 (RESULTS.md line refers to REMOTE_RESULTS.md).
