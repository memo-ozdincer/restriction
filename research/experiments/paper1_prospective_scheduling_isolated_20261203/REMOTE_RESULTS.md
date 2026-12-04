# Prospective order-statistic schedule — no advance unless feasibility gate passes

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

Calibration anchor PyZX50-top8 repeated wall: 0.371s, 0.371s, 0.411s. Shared-host timing varied materially even within calibration. Each non-anchor schedule timed once in randomized order; same 90% margin rule locked. Thus an over-budget result is a real prospective failure, not an invitation to re-select based on test timing. Timings not isolated from concurrent host workloads; no hard real-time guarantee.

Costs include actual proposal generation, all valid-draft exact validation, selected compilation, compiled validation, and result choice; Python imports/model load/compiler startup separate. One host, no cross-host ratios.
Setup wall 2.248s, compiler build 1.871s, initialization 0.350s. Calibration measured wall sum 23.349s; heldout sum 6.334s.

## Verification
All candidate roots, raw paths, compiler paths, validity, frame tie ordering, winners, weight/frame/source hashes saved. Independent reverse row-operation reconstruction verified counts: {'cal': 38, 'test': 21, 'raw_verified': 88785, 'raw_failed': 943, 'compiled': 30253}. No test-based scheduling or checkpoint updates. Raw and compiled schedules include repeated candidate sets with actual work repeated, not cached timing simulations.

**Decision:** At least one registered gate passes.
