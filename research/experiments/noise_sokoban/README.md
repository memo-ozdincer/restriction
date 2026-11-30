# Native push-Sokoban: generalizing internal-noise training

Registered before smoke. Hypothesis: independent internal noise during six recurrent thinking ticks teaches a computation that extrapolates to more ticks and longer-distance/multi-box Sokoban configurations even after noise is removed. Distinguish this from action-logit exploration using matched logit perturbation and fixed-budget ordinary control. This is actual push Sokoban, not full DRC reproduction. Native primitive moves walk or push a box; each model action chooses a legal push (walking is executed along deterministic shortest legal free path to the required standing cell). This removes walking search but preserves irreversible pushes and all push-order decisions; verifier replays native primitive actions independently. Terminal score is 1 if all boxes on target before push horizon; no progress or distance reward. Goal and environment distribution fixed across arms; only internal-noise mechanism changes.

Small randomly generated solvable boards, reverse-pull sampled from solved states. No generating walks, solver states or solution information available in training. Exact bounded BFS used to select training configurations with 1–3 minimum pushes, held-out fresh 1–3, longer 4–6 and two-box 4–6. Test on heldout distributions with noise-free 6/12/18/32 ticks. Fixed horizon 6 pushes (absorbing terminal and deadlocked states, padded compute). This is a small accessible benchmark, not evidence about Boxoban full benchmark.

Shared tanh graph recurrence, floor-node observations wall mask, goals, boxes, player reachable cells; reachable-cell mask is exact legal push accessibility (not a solution oracle). Candidate push readout uses cell embeddings for box, destination, required standing cell and shared role vectors. Train with REINFORCE, group-centered terminal only. Pair seeds and task draws, budget same. Native six-tick performance primary, longer tick extrapolation secondary. If ordinary baseline cannot learn, report no useful test rather than selecting on noise outcome. Exact board semantics and evaluation trajectories replay independently.

Cluster startup recovery: job 2978499 had an UnboundLocalError from
shadowing the banks function with the name of an evaluation variable.
All 12 arms failed before training. Renamed local variable (no scientific
change). Added subprocess CLI smoke across all three modes and ran
100-update fixed CLI (same1 60/64, same2 58/64, long1 33/64,
long2 35/64 at six ticks). Five tests passed. Retry only Sokoban.
