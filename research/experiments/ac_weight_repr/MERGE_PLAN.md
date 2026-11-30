# Donor-free ordinary-policy merging, registered 2026-11-30

Motivation: seed44 ordinary and failed-branch policies each succeed <5%
but midpoint weight merge succeeds 73.4% on a specific gateway root.
Statewise logit average is similarly successful (76.6%). Test whether
complementarity arises without any special exposure/reward donor, and
whether fixed synchronization improves standalone held-out behavior.

Eight paired blocks: four saved ordinary common checkpoints seeds42-45,
each with two independent continuation IDs 20261130/20261201. Saved
snapshots contain weights only, optimizer initialized to zero in every arm.
Original task bank and root schedule logic: per update 4 hard +4 moderate
groups ×32 rollouts, H64, binary terminal reward, grouping, native AC
graph/verifier, REINFORCE/Adam learning rate as upstream small experiment.
900 paired post-checkpoint updates in all arms; exactly 14,745,600
padded primitive proposals per block-arm. For fixed task schedule each
group draw independent of arm; each update has two disjoint balanced
half-batches 2 hard+2 moderate. Per-update/half RNG seed derived from
source and continuation ID; groups identically paired across arms.

Five arms:
- full: merge rollout arrays from both halves, single native update,
  no optimizer resets beyond common start.
- full_reset: full, reset optimizer every100 updates.
- half_serial_reset: one model receives two consecutive ordinary half
  batches, reset moments every100 paired updates. Tests smaller batch
  and twice updates as an alternative explanation.
- isolated_reset: two independent policy lineages, each gets one half
  per update, resets every100, no intermediate weight sharing. Report
  both final standalone policies, fixed endpoint weight mean, statewise
  probability and logit means, train-score-selected standalone.
- periodic_reset: same as isolated but every100 paired updates
  replace both parameter arrays by arithmetic midpoint before resetting
  moment state. Final standalone weights identical. No test-based
  selection, no tuning schedule. Endpoints all ordinary RL.

At same optimizer reset schedule, primary compare periodic vs full_reset,
half_serial_reset and isolated endpoint mean. Full no-reset is ordinary
reference; actual active rollouts/replay moves and optimizer update counts
recorded, equal padded proposal budget doesn't imply exact walltime.
Action-group mean centered return computed identically, independent
native replay every training success. Exact finite-horizon Markov recurrence
all original roots plus all400 length10 barrier roots. Report 13 reps,
387 non-representative variants, nine train canonical groups and four test
canonical groups separately, test groups excluding their 4 reps; same
cyclic-conjugacy family prevents claim of cross-family generalization.
No test-based model selection; train root score .25 hard barrier+.25 hard
control+.5 moderate only. Statewise ensemble actual inference cost twice
single model; not primary. Fixed endpoint mean vs train-selected
standalone reveals whether verifier-selectable improvement exists.
Separate this from reward modifications and failed-state exposure.
No significance-polishing extra runs; effect direction per paired block
and retention of training control. Literature: task arithmetic
https://arxiv.org/abs/2212.04089, RL task vector merging
https://arxiv.org/abs/2601.13572. Neither weight mean nor checkpoint sharing
novel; identifying exact pathway complementarity and improving discovery
under same terminal reward is empirical goal.

Broaden the previous frozen donor checkpoint comparison before interpreting
new training. Motivated by a separate rollback audit finding original
representatives may improve without their canonical variants. Re-evaluate
ordinary, branch, fixed midpoint, trunk/head hybrids, probability/logit
mean for all400 under the exact same recurrence and separate canonical
group splits. No coefficient or variant selection.
