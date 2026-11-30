# Failed-trajectory revival on Boolean linear transformation puzzles

Registered before any training, 2026-11-30. The hypothesis is that an
archived failed trajectory may contain a useful native prefix that
ordinary terminal-only learning has not made profitable yet. Fresh
continuation outcomes can select points without labels about distance,
usefulness, structure, or target solution. A mixed-success selector
should yield more trainable discriminator groups than uniform revival;
retrospective credit of verified successful full paths may translate
those repairs into access from ordinary starts. A separate generic
policy-drift selector asks whether changes in the learner since the
snapshot acquisition identify newly useful points.

Exact finite environment: invertible 4x4 matrices over GF(2), 20,160
states, 12 native row addition operations, goal identity, horizon 24.
Multiple fixed root matrices drawn stratified by exact offline distance
from identity, 8 per depth 2–8 (or fewer if unavailable), separately
sampled train and remaining exact held-out roots. Training sees only
bit-row one-hot state, never distances. Distances only stratify problem
selection and audit. Goal identity unchanged; correctness is independent
elementary matrix application to all 16 binary vectors.

Policy: 64 tanh hidden units, group-centered terminal REINFORCE/Adam,
ordinary common 600 updates, 900 continuation updates, 8 groups of
32 per update (four easy-root groups, four difficult-root groups).
Same fixed seed/root schedules. Intervention first 600 post updates,
then ordinary all-root specialization 300. Four paired seeds42–45.
Baseline and intervention use exactly same total padded proposal budget.
Active action counts, bank processing and added prefix-gradient tokens
logged separately. All paths stop on first success; exact root-only
H24 evaluation at common/switch/final.

At each update retain one random positive-depth snapshot per *failed
ordinary-root trajectory*, with exact action prefix and stored original
policy probabilities. Archive per root/depth reservoir of up to 16
distinct state records; source prefix chosen without reward or solver
progress information. All arms use same archive machinery; no snapshot
from held-out root or successful/suffix trajectory. Choose half groups
for continuation, root chosen by ordinary schedule, depth chosen
uniformly among available depths. Fresh continuation has residual
budget H-depth. If no bank availability, root fallback.

Arms:
- ordinary root-only.
- uniform failed-point revival; uniform snapshot within same chosen depth.
- mixed terminal selection: within depth, use fixed 25% uniform selection,
  otherwise maximize E[p(1-p)] of Beta posterior (prior Beta(1,1)),
  where evidence from fresh terminal outcomes of earlier continuation
  groups from *that same state+depth* only. Discount previous evidence
  by factor .5 when next visited to reduce stale policy statistics.
  Unseen uniform ties. No extra probe rollout budget.
- mixed+full: identical mixed selection, plus positive off-policy
  self-imitation credit to stored prefix only when suffix yields a full
  independently verified success. Group initial positive advantage
  weights old prefix, failures receive no new prefix credit; exact
  original suffix gradient retained; combined gradient norm rescaled
  to original suffix norm; no extra verifier or proposal budget.
- drift: same depth, 25% uniform or maximum Jensen-Shannon divergence
  between historical and current action distributions. No gateway labels,
  no prediction of solution; current distribution may change for bad
  reasons, so this is exploratory.

All continuation groups produce actual newly sampled suffix outcomes.
After intervention all arms train only root trajectories; no stored
paths or assistance at evaluation. Bank eligibility remains only from
failed original trajectories, not rewarded experience. Evaluate root
transfer and same-depth/deeper held-out exact finite-horizon recurrence,
mixed groups, unique revived states, reused full prefixes, success
given selected state, actual and padded actions. A larger reward
yield alone without better root policy does not establish transfer.
All states are invertible and equivalent in group sense; held-out roots
may be visited during training. This is an abstract mathematical
small-policy experiment, not language-model RL or hardware security.

Prior work: Ecoffet et al. Go-Explore (Nature 2021)
https://www.nature.com/articles/s41586-020-03157-9 establishes archive
return and explore; Jiang et al. Prioritized Level Replay (ICML 2021)
https://proceedings.mlr.press/v139/jiang21b.html uses estimated learning
potential/staleness to select levels. Neither is identical to our failed
prefix/same terminal goal and norm-matched retrospective credit, but
generic archive revival and adaptive learning-potential selection are
not novelty claims.

Related direct precedent: [Rollout Pass-Rate Control](https://arxiv.org/html/2605.05112v3)
steers binary-reward groups toward balanced success/failure outcomes,
reuses successful prefixes on hard tasks and failing prefixes on easy
ones, and masks those historical prefix actions from the gradient.
Our persistent failed-only bank with a per-state continuation posterior
and retrospectively verified prefix credit differs, but targeting mixed
terminal groups is established.
