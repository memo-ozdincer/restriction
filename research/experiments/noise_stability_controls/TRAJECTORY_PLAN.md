# Supplementary full trajectory consistency control

Registered before any local stability-control endpoint was observed. The
one-step consistency control uses detached predecessor states, which could
miss cumulative sensitivity. Add a stronger self-supervised control with a
full noisy twin unrolled for six ticks. Use a detached clean pre-addition
postactivation target at every tick/node, compare against the noisy
trajectory's pre-addition postactivation, and backpropagate through its full
perturbed history. Noise .3 on states of the twin exactly as original
intervention, but terminal RL reward/gradient stays on clean trajectory.
The additive noise on the current tick cannot be predicted, so regularize
pre-addition postactivation (which reflects the previous perturbations).
No intermediate truth labels. Existing gradient-norm calibration and two
preregistered strengths .25/1, all 19 same qualified prefixes, exact
RNG and optimizer. One auxiliary full forward and backward; extra
arithmetic explicitly counted, not a matched-total-FLOP claim. This
tests whether a stronger explicit consistency objective can substitute
for the noise intervention; not a reproduction of a cited paper.
