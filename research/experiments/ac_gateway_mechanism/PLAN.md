# Generic cross-root gradient conflict in the AC gateway experiment

Motivation: the original seed45 ordinary policy was 99.27% successful once
it reached the low-cap connected component but entered it only 1.42%.
The shared network learns simultaneously from many presentation roots.
Could their gradients interfere, suppressing access behavior even while
acquiring the downstream mathematics? This is a possible mechanism, not
a claim that gradients conflict merely because held-out behavior is bad.

**Registered before any training or gradient audit.** Fixed seed42–45,
same finite graph, bank and split, masks, MLP, Adam, original binary
terminal reward, group-relative advantage, root schedule, horizon (64),
group size (32), 8 groups/update, common 600 ordinary updates, 900
continuation updates. Fork exact optimizer, weights, archive. No
failure restores in either arm: all learning from ordinary roots.
Baseline is the unmodified original code. Intervention is generic
gradient surgery (PCGrad, Yu et al., 2020,
https://arxiv.org/abs/2001.06782) between gradients corresponding to
distinct sampled training root IDs. Duplicate roots combine contributions.
No root label, distance, certificate, gateway or held-out data is used
to change sampling, gradients, rewards, or task weights.

Each update computes original group-centered terminal gradient (all
active transitions denominator), and per-root contributions normalized
by the same denominator. Project each root's gradient against others
in deterministic independently randomized order when dot < 0. Sum
projected gradients and normalize aggregate to original raw gradient
norm; if no negative pair dot, use original gradient exactly. Zero
original norm => no update; zero projected norm => skip as cancellation,
count separately. Adam unchanged. Record number of pairs, conflict
fraction, projection cosine, zero cases, actual active calls, replay
moves, optimizer updates and matched padded slots. Extra gradient
computation and wall time separately reported, no extra interactions.

Decision: if broad held-out barrier entry and terminal success improve
across seeds without losing matched control/moderate competence, gradient
interference becomes a candidate mechanism. A seed45-only improvement
is not repeatable evidence. Negative rejects this specific dynamics
as remedy, not hypothetical interference in other forms.

After frozen checkpoints, exact finite-horizon value/first-entry
recurrences across the whole graph diagnose whether changed success
comes from access or downstream behavior. An offline separate exact
expected-return gradient audit compares common model's gradient for
ordinary training root mixture (half hard/half moderate) to each held-out
barrier root, using full state occupancies and differentiating the
native softmax; report cosine, not train on it. This test asks whether
training direction conflicts with held-out success locally, not whether
it caused the full historical trajectory. All root masks and certificates
are native and upstream graph hash verified. Every accepted attempt
independently replayed by baseline rollout. Root IDs and graph-derived
data used for audits only, never gradient selection beyond grouping by
ordinary training root.
