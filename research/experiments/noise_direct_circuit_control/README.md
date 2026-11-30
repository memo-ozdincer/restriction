# Missing direct-on-circuit noise arm

Hypothesis: prior direct ordinary RL failures could be explained by lack
of hidden noise rather than training on tiny primitives; test direct
noisy RL from the exact original initialization. Preserve circuit,
task generator, terminal all-output reward, action stream, optimizer,
rollout group, 1x and 5x counted node-tick budgets, inference and seeds.
Inject independent Gaussian .3 after every tanh during training only,
using separate seed+30000 generator; no extra calibration passes.
Compare with archived direct ordinary and frozen tiny ordinary/noise.
Four paired seeds × two tasks. This tests execution learning, not
synthesizing a circuit. Independent finite-difference check of noisy
backpropagation using repeated child references before launch.
