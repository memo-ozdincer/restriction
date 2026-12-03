# Reward-only cross-size Sudoku: native qualification before more elaborate direction
The moonshot is one frozen policy trained on boards smaller than 9x9, solving
public hard 9x9 and eventually 16x16 without search, external move masks or
solution supervision. First ask if a tiny parameter-shared recurrent solver
can acquire whole-board terminal reward competence on 4x4 and transfer to
6x6/9x9. Compare ordinary target masks vs broad clue-state exposure followed
by target specialization, same native validation. Generic curriculum is not
new; this is a bounded capability qualification, not an intervention claim.

Important literature cull: Nandwani et al. ICLR22 [2202.03229] already
demonstrate supervised recurrent relational models with value-set invariance,
train9 -> 12 exact99.63% and train9 ->16 exact27.31% (BIN; different generated
test puzzles, Table3). Tiny Recursive Message Passing [2610.18649v2] reports
99% Sudoku-Extreme with only16k parameters and deep target supervision;
PTRM [2605.19943] reports98.75% using stochastic inference. AdaC-GRPO
[2610.13184] studies adaptive curriculum and dormant reward signals. Do NOT
claim novelty for size transfer, recurrence, message passing, or easier
puzzles. Need genuinely reward-only and severe size/hardness transfer,
unassisted, before considering expansion.

Native task: assign all blanks in Sudoku, retaining input givens; terminal
reward 1 only if final grid has every row, column and box a permutation of
1..n. No per-cell rewards or target labels, no dynamic candidate mask or
explicit legal-move elimination. Static grouping axes are a clear graph
structural prior (not unrestricted LLM architecture); learned shared scalar
score over candidate values, no digit-ID parameters, variable board/value
count. Same block and weights at any n; only native board dimensions,
given-equality binary input and initial fill status. Aggregate learned
candidate states over all cells of row, column and box with same value and
all values of same cell via shared sum pooling. No solver or solution trace
fed to model. Fixed givens are copied by task grammar, not rewards.

Data: local deterministic generation via random valid boards and masking;
independent exact backtracking counts solutions up to2 (only unique
puzzles). The producer may obtain a valid completed board but training bank
contains **only givens**; no solution targets saved or used. All train/heldout
exact boards distinct. Train **4x4 ONLY**, ordinary masks 4–8 blanks; exposed
first600 updates half target masks/half broad1–8 blanks, final600 same target.
Same model init, 1200 updates, 48 puzzles per update, 64 samples/root, 4
loops; same common random stream; paired fixed CPU RNG bank indices and
actual samples logged, same terminal verifier both. No secondary shaped
objective. Per-blank independent categorical draw; exact joint score
sum of logps; group standardized terminal reward, groups with zero variance
contribute zero. Adam LR .001, clip norm5 (both). One seed chosen for
discriminating pilot; no seed collection. Parameter count and work logged.
Baseline classical naked singles and hidden singles propagation, plus
independent complete exact solver; report final whole-grid match not
per-cell score. Evaluation heldout 4x4 at 4–8 blanks, 6x6 at same blank
count and same blank fraction, 9x9 at same counts and same fraction, plus
128 actual official source hard9 questions sampled from
sapientinc/sudoku-extreme-1k test_hard.csv pinned
48941acb15ff8cc57f6fb355dded588ef6c3c2b8 (SHA256
5f9549fb2f38e2cbcb9a515733fdfb19d10c599f21d5c9e82ec20bca28e78c2c);
questions only. No training on6/9, no benchmark-derived selection or
supervision, no hyperparameter changes after outcomes. Freeze before
evaluation on every panel; 1,4,8,16,32 loop trace diagnostic, primary
unassisted greedy at4 and32. Use 128 boards per panel, compute all outputs
and record raw complete grids at each reported loop.

Qualification: >=80% heldout4 exact greedy at4/32 in at least one arm and
>=50% on 6x6 same-blank-count; then need >=10% 6x6 fraction-matched and
>=5% verified standard hard9, stronger than deterministic singles, before
further scale. If learns only local exclusion, no real transfer, cull
rather than inflate compute. 16x16 next test only if 9x9 hard qualifies.
Deepening tests on any verified hard9 exact boards would require mutation
counterfactuals and budget-matched strong learned comparators before claim.
Classical complete solver always succeeds and usually faster; do not
claim practical solver improvement. This bounded pilot needs no official
checkpoint because train-from-4x4 counterfactual cannot use trained9
checkpoint. Published strong baseline is disclosed nonmatched. A separate
frozen public trained9 check, if available, is external reference only.

Compute one H100 15min maximum normal compute def-zhijing, no more
training jobs absent qualified outcomes. Source, data, actual scheduler
and final compact outputs saved, weights inventory only if large.

Pre-training classical inspection: all 128 rows in each easy synthetic
panel are singles-solvable, so add independent fixed-seed 64 unique6x6
boards at 22–26 blanks selected *only by classical singles stall* (not
model performance), to distinguish propagation from beyond-single
reasoning. This is a new diagnostic, not a training bank. On official
hard9, singles solves16/128; serious gate >16/128 plus at least one
verified singles-stalled case. Native gate unchanged otherwise.
