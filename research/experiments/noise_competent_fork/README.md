# Pre-registered competent checkpoint forks

Question: can hidden-noise training improve repeated composition **after** a
primitive rule has already been learned? A second, prospective question is
whether table properties predicted from the prior 109-operation panel help
rank the new tables before outcomes are observed.

- 36 fresh distinct table draws, 18 each for cardinalities 3 and 4, six each
  iid, commutative and commutative-idempotent, from RNG seed 921811 + cardinality;
  reject exact duplicates from historical width-16 tables and within panel
  (not necessarily equivalent tables under symbol renaming).
- Two independent seeds 137 and 271; ordinary RL width 16, 3000 updates using
  *unchanged* previous finite-operation RL protocol, 24 prompts x 8 samples,
  six recurrent steps, depth curriculum, natural uniform leaves. Freeze the
  single predetermined final prefix checkpoint, no checkpoint shopping.
- Qualify iff **all C² entries** of the primitive table are greedy-correct
  at six ticks (enumerate all ordered pairs) AND native depth-3 expected
  correctness is >=95% on a predetermined 256-input bank. Record all 72
  prefixes including failures. No rescue training or replacement tables.
- Qualified checkpoint, including Adam and random-stream state, forks into
  frozen, ordinary 1200-update continuation and hidden-noise .3 1200-update
  continuation. Same examples, sampled actions' uniforms, noise draws (unused
  by ordinary), learning rate, optimizer and forward/backward node-tick budgets.
  Also keep raw frozen weights; record fork hash, terminal reward counts, native
  performance and primitive table retention.
- Natural-leaf banks at full depths 3/5/8/12, irregular256 and shared DAG32,
  shared by all three branches and both seeds (same table). Primary outcome:
  root expected accuracy at 2(D+1) on irregular256, paired noise minus ordinary
  gain, with frozen reference. Per-class counts/greedy correctness, any-gate
  and exact all-gate scores, first correct/persistently correct root ticks,
  ever-correct then incorrect counts, extended 4(D+1) horizon.
- Local intervention: sample noise-free hidden states of true classes from
  the same fixed DAG bank (all nodes, no selection by decoder), clamp child
  representations for all ordered primitive entries, randomize own initial
  state uniformly in [-1,1], 128 trials per entry, 32 ticks. Every branch
  uses identical true values, pool-index draws and random initial states.
  If a value has no observed states use its own encoded leaf state after
  32 ticks. Report entrywise terminal accuracy, initial/first/persistent time.
- Predictor (strictly prospective): ridge regression alpha=4 on previous
  unique width16 C3/C4 table-summary file, with standardized features cardinality,
  commutativity, associativity, idempotence, entropy/log2(C), identity-presence.
  Target previous RL-noise minus ordinary irregular256 expected accuracy. Freeze
  all coefficients and predicted gains in panel.json prior to training.
  Report fresh qualified table-level mean gains by above/below prior-median
  predicted-gain threshold and Spearman correlation (not a causal claim).
  The historical fit is weak/exploratory, not evidence of useful prediction.
- Additional predeclared behavioral prediction: qualified prefixes with frozen
  irregular256 accuracy <=85% should benefit more from noise than those above
  that level, and show a positive mean gain (>=10 pp target). This is a diagnosis
  of headroom, not a predictor available before any training. Report both strata
  and failed qualification denominators. Gates/thresholds cannot filter outcomes.

No noise during evaluation. No intermediate supervision. Native operation table
labels used only for the reward and checkpoint qualification, never as inputs.
Original baseline source copied exactly for reproducibility.
