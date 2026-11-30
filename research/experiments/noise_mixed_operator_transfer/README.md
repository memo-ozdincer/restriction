# Registered mixed-operation transfer

Hypothesis: a shared local recurrent network trained on homogeneous min and
cyclic RPS expressions may learn simultaneously reusable primitives even
without observing mixed expressions; internal noise increases the chance
that both primitives survive composition. Crucial distinction: transfer
from homogeneous to tiny mixed trees is tested before extrapolation.

Task symbols 0,1,2; min is ordered minimum; RPS returns a if (a-b)%3=1,
otherwise b (ties return the common input). Both commutative/selective,
RPS nonassociative. Distinct one-hot operator tags. Connectivity supplied;
only root sampled correctness for RL, only root class for CE. Architecture,
initialization, six-tick training, optimizer and batch/rollout replication
as capacity comparison. Eight fresh paired seeds 171--178, width16,
four objectives (ordinary/noise RL and CE), 3000 updates, 1800 clean prefix
then noise SD .3 if selected. Every training expression homogeneous in
phase 1; half of the task batch each operator. Root labels balanced by
exact conditional sampling. No mixed examples in phase 1.

Frozen evaluation of every phase-1 checkpoint: primitive 18 ordered
entries exhaustively; homogeneous depth3 (6561 inputs per op, per-output
class), tiny mixed depth2 exhaustive (486 input/operator combinations),
mixed depth3 uniform and target-balanced, full depth8 and irregular
256-leaf mixed trees, shared DAGs with arbitrary fanout, root-changing
counterfactual pairs with same leaves/topology and exactly one nonroot
operator flip. Report per-class and all-intermediate-node predictions
where feasible, root correctness, pair-both-correct, and bank hashes.
Inference always noise-free. Native ticks=6, primary OOD=2(D+1).
Qualification: every primitive table entry greedy-correct, >=99%
greedy accuracy separately for each class on homogeneous depth3.
Report all unconditional results and qualification counts; no model
selection by held-out outcomes.

If any qualifying checkpoint fails tiny mixed transfer (strict <99%
on exhaustive mixed depth2), extend every phase-1 checkpoint with two
1200-update continuations, from identical weights, moments, timestep and
PRNG states: homogeneous-only vs half homogeneous/half mixed examples.
Mixed train depth limited to 2--3, labels balanced; learning objective
and noise condition remain unchanged. Hold primitive and deep banks
fixed. Report all pairs plus phase-1 endpoint. This discriminates
composition experience from merely extending training.

No new hyperparameter tuning. Predefined bank seeds and fresh initial
seeds. Equal rollout and node-tick budgets within every comparison.

A separate frozen structured-DAG check (registered before phase-1
results): eliminate unused-node ambiguity of random DAG banks. Eight
leaves, 12 layers of 8 binary gates with cyclic neighbor connections,
then a balanced final reduction, so every gate lies in the root's
ancestor cone and earlier computations are reused. Uniform and
root-class-balanced input/tag banks, and root-changing paired flips
at a non-root gate. Evaluate all phase endpoints, not just successes.
