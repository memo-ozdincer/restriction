# Fresh-seed reliability of tiny NAND executors

Hypothesis: width2 (22 parameters) finds reliable compositional execution
more often than width4 (58 parameters); the previous uneven width curve
might reflect basin selection rather than monotonic expressivity.
Prespecified 20 fresh paired initializations, seeds 100–119, both widths,
four conditions (ordinary/noisy terminal RL, ordinary/noisy terminal-label
CE). Exact original capacity training configuration (3000 updates, common
ordinary prefix1800 within objective, 24×8 rollouts, six recurrent ticks).
No checkpoint selection: final update 3000 for every seed, including all
failed native policies. Train once, score every checkpoint on the same
frozen battery; report independently trained model counts.

Battery:
1. All 65,536 ordered 8-bit operand pairs on the existing carry-save NAND
   multiplier. Truth independently computed as integer products. Exact
   greedy all-output score at registered 2(D+1) ticks, no early exclusion.
2. Identical 64-bit addend pairs on ripple vs prefix adders: 32 uniform
   pairs and 32 forced long carry-chain pairs; record correctness and
   first persistently correct tick over 4(D+1), plus registered score.
3. Every gate in two 100,000-gate NAND DAGs (depth10 and100), four
   external input assignments each. All gate outputs checked, not just
   final layer. Same registered and extended horizon.
4. A predetermined 32-pair subset of the multiplier bank for tick timing.
Pass criterion: exact greedy correctness of EVERY registered-horizon
battery case, regardless of native score. Report extended-horizon rate
on timing subset separately. No claiming universal competence from finite
battery. Distinguish sampled probability from greedy output correctness.

Computational budget: batch multiplier exhaustive evaluation (not shortcut
by skipping nonqualified seeds); reuse same immutable circuit/data seeds.
Source baseline copied verbatim. No changes to training reward/optimizer.
