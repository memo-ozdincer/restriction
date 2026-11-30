# Temperature-distribution training and learned gateway access

Hypothesis (registered 2026-11-30, before running): the previous AC
ordinary learner has good downstream continuation but concentrates
away from rare gateway-approach actions. A bounded change in the
training policy's distribution (temperature), without modifying the
goal, starting states, reward, tasks, optimizer, legal actions or
verifier, may preserve/rediscover that behavior. The important result
would be retained improvement at ordinary T=1 on unseen registered
roots, not test-time stochastic rescue.

Prior checkpoint audit on seed45/root340520: ordinary exact H64
entry 1.4216%, finish conditional on entry 99.27%; branch entry
91.7452%, finish conditional on entry 99.95%. Prior branch gain
dominated by one seed/root. We do not change training data based on
this root, use its trajectory, or optimize an oracle metric.

Controlled baseline: import exact previous ac_barriers source.
Four paired seeds 42–45, same task bank, exact graph and policy
architecture, H64, 8 groups of 32 rollouts, 600-update common prefix
then 900 updates, same ordinary Adam and group-centered terminal
return. Preserve policy/optimizer/archive at the common fork.
Compare:

- ordinary: T=1 throughout;
- constant: T=2 for first 600 post-fork updates;
- episode mixture: independent temperature T=1,2,4 with probabilities
  1/2,1/4,1/4 chosen once per rollout for first 600 post-fork updates;
- step mixture: same temperature marginal sampled independently per
  active step for first 600 post-fork updates.

All interventions switch back to T=1 for the final 300 updates.
Temperature choices from independent RNG stream, matched root schedule,
padded primitive slots and stopping rule. Logit gradient is exactly
(score one-hot minus tempered policy)/T for actual sampled temperature;
no entropy/novelty/length/gateway reward. Preserve native sampler,
independent terminal replay, start state and legal mask. All four
conditions use identical primitive budget. Actual interactions, gradient
updates, mixed groups and temperature counts reported separately.

Offline diagnostic: exact (numeric DP on certified finite graph)
frozen-policy probabilities for historical ordinary seed42–45 at T=1,2,4
and final policies evaluated at T=1 (before/after switch where practical).
Report entry and conditional completion on all held-out barrier roots, and
ordinary terminal performance on all held-out controls and moderate roots.
No DP output or barrier labels enter the learner. Training only uses
ordinary root selection (same hard/moderate split as prior experiment).
Existing task bank family restriction and small model remain limitations.
No claim of asymptotic impossibility.

Decision: support distribution-level intervention only if final unassisted
root performance improves across several paired seeds and not merely
one root, with non-barrier competence retained. If only T>1 inference
rescues trajectories, that is a search result, not learned transfer;
if gains vanish during T=1 specialization, that suggests ordinary
learning dynamics erase rather than preserve wider access. Compare step
vs episode mixture to distinguish broad marginals from coherent
trajectory-scale stochasticity. No scale repeat absent a discriminating
finding.
