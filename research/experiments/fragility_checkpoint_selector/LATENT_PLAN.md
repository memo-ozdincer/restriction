# Outcome-motivated second selector: native latent dynamics

Registered after the first fixed native robustness selectors failed (0/12
base trajectories with high transient capability selected by robustness).
Previous independent snapshot audit suggests portable local mark is rare,
but whole-state goal-conditioned persistence more common. Test generic
features on the same native 1–2 board bank, not long boards. This is a
second exploratory rule family, not a new untouched replication.
No thresholds or features tuned against OOD results.

Per checkpoint, original task observation and exact terminal verifier:
1. Goal-off persistence: compute six ticks with true goal, then remove only
   goal marker and continue 6,12,26 ticks. Score minimum verified terminal
   probability per board over total12/18/32 ticks. This is diagnostic
   altered input, not comparable native performance, no new reward.
2. Goal selectivity: at 18 ordinary ticks, compare hidden states with
   counterfactual no-goal (from zero). For each true-prefix junction,
   projection of goal influence on correct vs distracting candidate
   through normalized own output direction; score mean across boards
   of the minimum signed margin across native true-prefix junctions.
   No handpicked latent coordinates or long board-derived directions.
3. Nuisance robustness: use alternate goal on opposite current branch
   of same native geometry (reachable leaf), compute its six-tick
   hidden state. At sixth true-goal tick add isotropic random valid-cell
   perturbation whose whole-graph L2 equals h_true-h_alt per state.
   Clip to tanh range; continue with original goal. Score minimum
   verified terminal probability per board at total12/18/32 ticks.
   Fixed nuisance RNG seed 192002, no tuned perturb size.
4. Additional generic predictors: mean normalized h31→h32 change,
   goal swap sensitivity (opposite reachable goal, readout difference),
   target vs distractor goal influence norms, goal signal/nuisance
   ratio. Report actual diagnostic compute, not free extra access.

For three intrinsic rules above, choose highest score among captures
with native6≥.95; fallback native6 max if none, tie earliest. This
gate comes from preserving competent native task behavior, not OOD.
Freeze choices/hashes before using archived fresh long scores for
these new rules. Also test a clearly labeled **supervised diagnostic**:
ordinary ridge regression λ=1 on standardized predeclared features
(Native6, robust, robust-coast5, coast drift, goal-off, selectivity,
nuisance robustness, adjacent residual, swap sensitivity, target norm,
wrong norm, signal/nuisance). Fit only base seeds42–45 capture-long18
labels from the already generated Phase B artifact, predict all seeds
46–49 and select best predicted checkpoint among native6≥.95.
No threshold search, no fitting or tuning with confirmation labels.
Confirmation labels were already seen in aggregate in the first
experiment; this evaluates out-of-fit prediction, not pristine
prospective replication. Supervised diagnostic is not a heldout-free
deployment method. Compare all results against same native/final/random
and fresh long oracle, with all choices saved. No training.
