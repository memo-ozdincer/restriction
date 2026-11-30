# Feasibility-preserving constructive MIS follow-up

Motivation: one-shot terminal MIS policy had a large feasibility/quality
tradeoff. Noisy arm had 100% validity on cubic graphs but selected only
~9.3% of vertices; min-degree greedy selects ~44%. Hypothesis: if feasibility
is supplied by the ordinary problem's legal-action interface (not solution
labels), noise may improve selection quality beyond avoiding violations.

Both arms share a constructive policy: at each action, choose one vertex
from the remaining induced graph, then delete it and its neighbors. Continue
until no legal action. Thus every completed output is an independent set;
choosing a vertex is not necessarily optimal. Learner sees current induced
graph, original random node feature, current degree; legal mask enforces
only graph constraints, no optimal action, solution graph, or reward before
termination. Tied 16-channel tanh graph recurrent policy evaluates 3 ticks
per choice from zero state. Masked categorical action samples, whole
trajectory log likelihood, terminal cardinality reward with group-relative
advantage. Exact independent-set verifier, no intermediate reward.

Eight paired seeds 42–49, same cubic n8/12/16/20 distribution, 12 tasks ×8
rollouts, 1200 updates, common ordinary prefix600, then ordinary/noisy .3
hidden perturbation after each recurrent activation. Fixed n/2 decision steps
during training padded for inactive trajectories (every independent set in
a cubic graph has <=n/2 vertices because 3|S| edges must go outside S).
Compute/proposal budgets and RNG draws identical. Final checkpoint only.
Frozen no-noise eval on exactly the original fixed 160 held-out graph
bank (same topology/features and fixed uniforms), all sizes through n256,
greedy/stochastic, 3/6 recurrent ticks per choice. At eval pad up to n
steps if necessary (nonregular ER graphs can have larger independent sets),
stop when everyone done. Compare exact reference optimum for n16/20 and
regular bipartite banks, min-degree and random-priority maximal-set baselines.
Primary n128/256 cubic 3-tick greedy size fraction and paired seed gain.
This new environment/action representation is a follow-up motivated by
the one-shot feasibility confound, not a one-factor comparison to its
architecture; within this new experiment only noise differs.
