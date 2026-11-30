# Compositional generalization discovery screen — 2026-11-30

Hypothesis: terminal-only RL with recurrent hidden-state noise can induce
large extrapolation gains in domains other than NAND and addition, especially
where a local learned computation is applied recursively. Screen seven
distinct operations with three paired initialization seeds each. Train only on
depth 1–3 trees; compare ordinary continuation against independent Gaussian
hidden noise (0.3) after a common 1800-update ordinary prefix. Both arms have
the same rollout and update budgets; no intermediate labels. Evaluate frozen,
noise-free on depth 3, 5, 8 and irregular 64/256-leaf trees, with matching ticks.
No selection on held-out outcomes; report failures and native competence.
The decision is which domains merit deeper independent tests. This is a
discovery screen, not a population estimate or a claim of algorithm learning.

Domains: mixed Boolean formula evaluation (AND/OR/XOR), ordered Boolean
implication, modular arithmetic expression evaluation (addition/multiplication
mod 3), modular multiplication mod 5, lexicographic comparison (combine
two comparisons), composition of Boolean functions (four possible maps),
and minimax tree evaluation over three values. All labels are verified
by a second recursive evaluator. Architecture is a shared recurrent tree
network, with distinct left/right channels for ordered operations and shared
channels for commutative operations. Output is categorical root value only.
Train 3000 updates, batch 24 x 8, 16 channels, six ticks, Adam .003.
Balanced classes for all training and evaluation, using exact conditional
sampling via dynamic programming under independent uniform leaf/operator draws.
This prevents deep absorbing operations from degenerating into constant labels. No reference trajectories or intermediate reward. Report greedy,
sampled and expected terminal accuracy, mixed rollout groups and node-ticks.

## Launch
Remote snapshot: /scratch/memoozd/rrl/noise-composition-discovery-20261130.
Slurm 2981485, def-zhijing, debug. 42 independent jobs within one node.
Preflight on Mac lacks Lean/GPU dependencies (irrelevant to the standalone NumPy screen);
three unit tests passed, including scalar operation checks and finite-difference gradients.
Initial SSH batch authentication failed, then the user restored access. Local and remote
source SHA-256s matched before launch.
