# Frozen scaling and local robustness audit

User-requested extension registered before root-phase outcomes. Evaluate
every final checkpoint, no new training or selection. Main fixed target
remains exact ten gates. Vary recurrent computation ticks 1,3,6,12,24:
exact root hit probability over all certified shortest paths, and
sampled heldout goal-walk radius4/5/8/10 terminal success at H10. Vary
native action horizon 10/16/24/32/64 at fixed inner ticks3 and12; longer
action horizons relax the original optimization budget, so treat as
separate diagnostic, not exact ten-gate solution. All banks shared
within task/horizon; root 1024 proposals, each local radius256.
Randomized internal initial state [-1,1] at each action (test only)
measures terminal robustness under matched perturbation, not greedy
action agreement. Exact probability under clean stationary policies;
sampled robustness outcomes only. Architecture raw fixed permutation
input cannot extrapolate to different wire count/target; this explicitly
tests difficulty/compute scaling, not true size generalization.
