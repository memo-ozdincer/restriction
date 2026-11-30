# Rare reversible synthesis: can noisy small-task learning rescue failed transfer?

Prior exact four-wire generalized Toffoli synthesis: certified minimum ten
gates, only 39 shortest solutions, uniform success 3.46e-14. Ordinary RL
and every prior near-goal exposure schedule failed from identity, even
after >2 million assisted successes. Exact offline search required
millions of states. This is not an unsolved mathematical problem or a
claim to beat exact synthesis, but a nontrivial previously failed learned
search target. The input is the current permutation, not a solution graph.

Hypothesis: recurrent hidden-noise training on native goal-local states
can learn a more transferable action policy than ordinary recurrence.
Use exact existing target, 32 gates, horizon10, 64 episodes/update,
terminal equality reward and original goal4→root schedule. New stationary
per-action recurrent policy (3 tied tanh ticks, 32 hidden channels, one-hot
state), group-centered terminal REINFORCE, Adam .003. New ordinary
architecture control is necessary; no comparison claiming same architecture
as prior linear baseline. Four paired seeds 42–45, ordinary common goal4
prefix3000, then 3000 goal4 updates, then 4000 identity-only. Factorial
noise .3 in second exposure phase and/or final root phase. Additional
root-only control with same total trajectory budget. No oracle distances,
path labels, or solution information in training. Report native exposure
success, heldout independent goal-walk depths5/8, exact clean root
probability summing all 39 certified solutions, root training hits and
verified trajectories; root probability audit never influences training or
selection. Fixed final checkpoint. If all root phases have zero hits,
report as failed discovery even if probability changes.
