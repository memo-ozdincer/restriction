# Prospective order-statistic schedule — no advance unless feasibility gate passes

**Registered design:** empirical finite correlated portfolio calibration rather than an assumed iid distribution. 64 random GL8 calibration roots; three further disjoint 64-root heldout panels. Exact same frozen neural checkpoint/public PyZX and deterministic compiler. All selection decisions frozen in LOCK.json before any heldout schedule execution.

| Wall budget (s/64 roots) | Calibration schedule | Heldout mean | Actual panel seconds | All feasible? |
|---:|---|---:|---|---|
| 0.901 | joint: neural-8-4 | 18.458 | 1.695/1.724/1.438 | False |
| 0.901 | restricted: neural-4-1 | 19.380 | 0.676/0.703/0.509 | True |
| 0.901 | pyzx: pyzx-50-4 | 18.479 | 1.624/1.748/0.707 | False |
| 0.901 | pyzx_fixed: pyzx-50-8 | 18.167 | 1.788/1.683/0.979 | False |
| 0.901 | neural_fixed: neural-8-8 | 18.281 | 1.766/2.028/2.054 | False |
| — | joint vs restricted paired wins/ties/losses | [102, 90, 0] | score gain 0.922 | **advance False** |
| 1.802 | joint: neural-16-8 | 18.031 | 3.051/3.044/1.802 | False |
| 1.802 | restricted: pyzx-16-16 | 18.375 | 2.150/2.222/1.093 | False |
| 1.802 | pyzx: pyzx-32-8 | 18.328 | 1.406/1.715/0.821 | True |
| 1.802 | pyzx_fixed: pyzx-50-8 | 18.167 | 1.788/1.683/0.979 | True |
| 1.802 | neural_fixed: neural-8-8 | 18.281 | 1.766/2.028/2.054 | False |
| — | joint vs restricted paired wins/ties/losses | [79, 83, 30] | score gain 0.344 | **advance False** |
| 3.603 | joint: neural-32-32 | 17.620 | 7.222/7.701/6.489 | False |
| 3.603 | restricted: neural-32-32 | 17.620 | 7.222/7.701/6.489 | False |
| 3.603 | pyzx: pyzx-50-50 | 17.786 | 6.920/6.989/3.513 | False |
| 3.603 | pyzx_fixed: pyzx-50-8 | 18.167 | 1.788/1.683/0.979 | True |
| 3.603 | neural_fixed: neural-8-8 | 18.281 | 1.766/2.028/2.054 | True |
| — | joint vs restricted paired wins/ties/losses | [0, 192, 0] | score gain 0.000 | **advance False** |

## Raw findings and scope

Calibration anchor PyZX50-top8 repeated wall: 0.885s, 1.802s, 1.929s. Shared-host timing varied materially even within calibration. Each non-anchor schedule timed once in randomized order; same 90% margin rule locked. Thus an over-budget result is a real prospective failure, not an invitation to re-select based on test timing. Timings not isolated from concurrent host workloads; no hard real-time guarantee.

Costs include actual proposal generation, all valid-draft exact validation, selected compilation, compiled validation, and result choice; Python imports/model load/compiler startup separate. One host, no cross-host ratios.
Setup wall 4.325s, compiler build 1.136s, initialization 1.021s. Calibration measured wall sum 85.969s; heldout sum 77.260s.

## Verification
All candidate roots, raw paths, compiler paths, validity, frame tie ordering, winners, weight/frame/source hashes saved. Independent reverse row-operation reconstruction verified counts: {'cal': 38, 'test': 30, 'raw_verified': 111403, 'raw_failed': 1365, 'compiled': 48063}. No test-based scheduling or checkpoint updates. Raw and compiled schedules include repeated candidate sets with actual work repeated, not cached timing simulations.

**Decision:** No registered advancement. Scope of the finite-pool equation remains correct, but wall-calibrated scheduling as implemented is not deployment-qualified. The measured timing drift is an independent operational issue; a later isolated-resource calibration could test the mechanism, not rerank these heldout results. Preserve cheaper classical comparators and do not claim a quality win unless both methods meet a common actual wall constraint.
