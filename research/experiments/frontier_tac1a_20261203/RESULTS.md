# TAC-1a outcome — advance offline signed update, provisionally

**Registered gate PASS, not a general superiority claim.** On the locked final-step three-point LR grid, signed replay + anchor reaches 16.1934% exact native shortest-hit probability on the 91 held-out rare roots with all-state q 96.7989%, within the frozen 98.4361% baseline minus 2 pp floor (96.4361%). The best eligible root-balanced anchored RFT reaches 8.5516% (+7.6418 pp signed advantage), and the identical-positive-coefficient anchored arm reaches 3.1386% (+13.0548 pp). Both comparisons exceed the registered five-point threshold. This is a **finite** LR grid, not a continuous Pareto optimization. Do not claim signed update is universally better or that online conditional sampling has been validated.

## All registered final endpoints (percentage units)
| Arm | source LR scale | Rare mean q | All mean q | Eligible | Rare greedy exact /91 |
|---|---:|---:|---:|---|---:|
| Positive only | .3 | 2.2109 | 96.0301 | no | 2 |
| Positive only | 1 | 19.0110 | 94.0500 | no | 17 |
| Positive only | 3 | 23.7813 | 91.2938 | no | 21 |
| Positive anchored | .3 | 3.1386 | 97.8410 | yes | 3 |
| Positive anchored | 1 | 22.5896 | 96.0998 | no | 21 |
| Positive anchored | 3 | 23.8031 | 95.0965 | no | 20 |
| Root-balanced RFT anchored | .3 | 8.5516 | 96.5102 | yes | 7 |
| Root-balanced RFT anchored | 1 | 23.8978 | 95.8216 | no | 22 |
| Root-balanced RFT anchored | 3 | 24.2939 | 95.4111 | no | 22 |
| Signed | .3 | 1.0880 | 98.3545 | yes | 1 |
| Signed | 1 | 16.5646 | 94.8502 | no | 15 |
| Signed | 3 | ~0 | 0.6045 | no | 0 |
| Signed anchored | .3 | 1.0982 | 98.1554 | yes | 1 |
| **Signed anchored** | **1** | **16.1934** | **96.7989** | **yes** | **14** |
| Signed anchored | 3 | 28.2442 | 86.2271 | no | 26 |

At identical LR1, both anchored RFT and positive-only actually have greater rare-root q than signed, but exceed the allowed competence loss. The positive-only miss is merely 0.3363 pp below the floor, and RFT 0.6146 pp below. Intermediate LR or anchor strength could conceivably close the retention miss: no post-hoc tuning was performed. Descriptive checks across all fixed 40/80/120/160 checkpoints did not reveal an earlier eligible positive/RFT point beating signed; both controls' best eligible points remain final LR .3. At those three eligible endpoints, pass@32 is 18.68%, 12.03%, 3.34% and pass@128 19.65%,13.58%,3.45% (signed, RFT, positive). Exact q is dynamic-programmed on shortest legal CNOT paths with no conditional sampling at inference.

## Idiosyncratic trajectories, not merely means
Signed LR3 without anchor falls from native 98.4361% to 12.08% at step40, 1.00% at80, 2.28% at120, 0.60% at160; its exact training-panel competence dwindles to ~0.0001%. The same signed negative signal at LR1 with anchor instead steadily recovers tail q (7.69%, 8.13%, 11.76%, 16.19%) and maintains final all-state q96.80%. It has cumulative actual Adam weight displacement norms 1.2174, versus eligible RFT's .5029 (not matched-norm endpoints). Training competence panel is a fixed 256 training-only easy roots, exact native shortest-hit q; actual gradients and displacement norms per step, panel minima/maxima and full native metrics each 40 steps are in all reports.

Compared with strongest eligible RFT, signed newly pushes six held-out roots above q=.9, losing **none** of RFT's q≥.9 roots (9511,9512,14602,14603,14747,14326). Examples: 9511/9512 go from essentially zero under RFT to .99999 under signed; 14602/14603 from .01439 to ~1; 14747 .00121→.99654; 14326 essentially zero→.99971. Compared with eligible positive-only there are ten q90-rescued and zero q90-lost roots. These may be structurally related (adjacent IDs have near-identical scores), so do not treat them as six independent discoveries. All 91 paired root probabilities in `paired_roots.csv`; original predictor greedy sequences and probabilities are in `diagnostics.json`. Actual group archive: 1,337 unique roots over 2,560 groups, 247 repeated roots, 444 mixed groups, 17,150 valid failed proposals, of which 12,513 repeat an identical failure path at that same root across different groups despite within-group failure uniqueness. That provides concrete repeated negative exposure, not proof that specific failures caused the six rescues (held-out roots excluded from admission).

## Provenance and compute
Trillium CPU job 3014047, account def-zhijing, one 192-CPU allocation, 15 independent single-thread arm processes; wall 37s (each arm ~22–23s); numpy 2.4.2, Python 3.11.5. Original source and run hashes validated before execution. Local and remote independently prepared bank arrays (including anchor and competence panel) are exactly equal. Replayed 327,680 original physical proposals / 1,843,200 action decisions, 231,648 valid, 214,498 valid successes. Zero new proposals; original failures and all invalids accounted. Signed and positive share exactly their positive coefficients, source optimizer and gradients, identical batch rows, same anchor when active. Root-balanced RFT uses all hits including homogeneous groups. Final weights stay locally and at /scratch/memoozd/rrl/frontier-tac1a-20261203/results; not necessary to commit bulk checkpoint duplicates. Full independent source DP and verified packed proposal replay are available. Source SHA, input SHA, job log, fixed bank, scripts, compact all-arm reports and diagnostics make the comparison reproducible.

**Next decision:** advance offline signed to a prospectively registered disjoint-bank/test gate or frozen first-hit Lean diagnostic under the governing frontier, not direct expensive training and not continuous grid claims. Neither this result nor the earlier failure-conditioned bank establishes clipping validity or a general online sampling advantage; logged behavior likelihoods remain a missing control.
