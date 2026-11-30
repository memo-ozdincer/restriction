# Gateway credit assignment diagnostic

Registered 2026-11-30 before training. The cap-11 Andrews–Curtis
baseline reached a necessary mathematical region with probability
1.42% on one held-out root while finishing with 99.27% probability
conditional on entry. Branching raised entry to 91.75%, but only one
seed/root drove the aggregate. Hypothesis: ordinary terminal RL's
credit allocation may concentrate policy updates on common successes
or actively penalize long failed routes, suppressing access to otherwise
acquired execution skills. Alter only generic advantage calculation.

Use existing native graph, task bank, 12 actions, MLP architecture,
terminal verifier, RNG schedule, Adam, initial 600-update common fork,
900-update continuation, 64-step horizon, eight groups of 32, four paired
seeds 42–45. No branching, no supplied states, no shape reward,
no distance/length/oracle information in training, no held-out rollouts
used in updates. Use unchanged common phase and ordinary control from
ac_barriers/run.py. Test three independent post-fork changes:
- std: divide the original per-time, per-root group centered terminal
  advantages by their Bernoulli standard deviation, skipping constant
  groups exactly. Upweights groups with rare wins.
- positive: clamp negative centered advantages to zero; only verified
  success trajectories contribute positive gradient. No reward on failures;
  this is biased credit allocation, not equivalent to vanilla PG.
- episode: divide each original centered advantage by that episode's
  active trajectory length, then multiply by batch mean active length,
  so each episode receives comparable total nominal weight rather than
  long failures disproportionately contributing. This is also a biased
  policy gradient, not claimed equivalent to preserving the objective's
  estimator, while terminal criterion unchanged.
All arms generate from roots and use same padded proposal slots;
actual action counts and gradient updates logged. Evaluation identical
ordinary root-only. Existing four test barrier roots are exploratory
diagnostics, not a fresh mathematical family. Additional seeds are not
planned unless a particular result motivates a discriminating test.
Primary endpoint overall held-out barrier successes and paired root/seed
distribution, alongside control and moderate competence. Diagnostic
entry/finish frequencies. Exact finite-graph recurrence for a previously
identified gateway only if any meaningful change observed; no optimization
against this test diagnostic. Report failure and individual differences.

## Post-result diagnostic (no training)

All three credit variants improve aggregate held-out barrier hit counts,
but are inconsistent across seeds and lose ordinary moderate competence.
Most notably, every credit variant's largest gain occurs at the same
previously identified test root 340520, albeit with a **different seed**.
This motivates evaluating exact 64-step Markov-chain hitting
probabilities for every saved policy on all held-out roots, for both
terminal success and entry into the independently certified low-cap
component. Compare the conditional success probability, not just sampled
counts. This is retrospective explanation, not a criterion for selecting
training recipes. No additional training runs.
