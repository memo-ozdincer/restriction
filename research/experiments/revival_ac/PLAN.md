# Failed native trajectory revival: terminal-outcome selection

Registered before sweep. Prior AC branch norm-full-credit then ordinary schedule
improved representative holdout success 13.45% vs ordinary 3.20%, but localized.
Question: does choosing failure-bank replay points by empirical fresh terminal
outcome improve unassisted performance beyond depth-matched random selection?
Does full-prefix credit contribute separately?

Reuse exact native graph, bank, model and verifier, common 600 ordinary updates,
600 revival updates followed by 300 ordinary root-only, four seeds 42–45; H64,
8 groups x32. Freeze prior baseline source. Native root-only comparator with
900 ordinary continuation. Revival 2x2 factorial selector uniform vs mixed-signal
and credit suffix-only vs norm-matched full-prefix credit; no extra probe batches.
Each update half groups revive from per-root uniform reservoir of one positive-depth
snapshot per failed root episode, precisely as prior study. Draw uniform anchor
and use its exact prefix depth. Uniform chooses anchor; adaptive chooses among
same-depth bank candidates, 25% uniform exploration, otherwise maximizes empirical
mixed-signal score p(1-p), posterior mean p=(wins+1)/(attempts+2). Unknown points
score 0; ties random. Evidence keyed by root/state/depth, only measured on fresh
32-slot suffix rollouts, discounted .8 per elapsed 100 updates. Score never uses
graph oracle, mathematical progress, state distance, previous failed suffix or
held-out data. Depth availability may diverge as policy changes: log distribution.
Only failed root archive. Complete original prefix + new sampled suffix independently
replayed for every reward. Compare root-only eval, same heldout representatives and
seed, record source depth, unique states, fresh mixed/success counts, actual/padded
calls, prefix gradient tokens. Evaluate switch/final. Full prefix uses existing
norm-matched off-policy positive-prefix rule (not PG), no reward on failures.
Offline exact graph DP may audit all 400 barrier roots by prior split; never train.

Adaptive success means beating uniform credit-matched root outcomes while retaining
moderate competence; more suffix successes alone does not show better learning.
If selector revisits easy points, inspect empirical mixed rewards and unique state
counts. No additional seeds for significance.
