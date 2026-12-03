# Outcome-only RL for a reusable latent program workspace

Two Ouro-1.4B policies trained on the same programs and received only exact terminal token rewards. The ordinary policy could read source keys while answering. A second could see program information only through the hidden states of six fixed comment tokens prepared before its question. Parameter initialization, 1,572,864 trainable Q/V adapter parameters, optimizer, 192 opportunities to update, program stream and 49,152 sampled proposals per arm were matched. All evaluation families were structurally withheld; lengths 5–6 and +2 queries were excluded from training. One initialization. [Registration](PLAN.md) · [Trainer and inputs](train.py) · [GPU accounting, weight and evidence checksums](results/scheduler.txt)

| Policy, native inference interface | Correct answers /312 | Both versions correct on changed queries /70 | New +2 pairs /35 |
|---|---:|---:|---:|
| Frozen, source visible | 192 | 7 | 2 |
| Ordinary RL, source visible | 307 | **69** | **29** |
| Sealed RL, source sealed | 67 | **0** | **0** |
| Sealed RL, source restored | 155 | 2 | 0 |
| Frozen, source sealed | 19 | 0 | 0 |

**What ordinary RL learned.** In the disjoint holdout 52/70 changed pairs need only one copy lookup. The ordinary checkpoint solves all 16 of the two-copy pairs and one of the two three-copy pairs; the frozen base solves none of these 18. This is modest program execution in a small grammar. [Dependency-depth audit](depth/RESULTS.md)

**What failed.** The sealed model received 6,949 rewards, with 1,458 of 1,536 groups containing both successes and failures. It made 192 nonzero-contrast updates. It preferred the digit 2 on 235 of 312 held-out native questions; single-answer improvement concealed its failure on every source-sensitive pair. Ordinary training had 119 mixed groups and 46 supported updates, yet it learned the counterfactual distinction. The data rule out absence of sampled rewards; they do not establish that the updates carried source-specific signal. [Independent audit, raw trace and blind-control limitation](analysis/RESULTS.md)

**Practical baselines.** A frozen self-authored three-register text note solved 10/70 native changed pairs and 5/35 held-out +2 pairs. Its ordinary cached competitor solved 7/70 and 2/35. Including note creation, six serial queries took 818 ms versus 473 ms with ordinary prefix caching. Greedy BF16 implementation variants can flip marginal answers: frozen cached source got 193/312 versus 192/312 in the training evaluator. [Explicit notes](notes/RESULTS.md)

The terminal-RL experiment ran in 2m46s on one H100 with def-zhijing, job 1474682. All original phase-one source checksums refer to commit 05d5954; a later change to train.logits adds a continuous attention bias only when given a float, for the registered continuation. Checkpoints are on Trillium under /scratch/memoozd/rrl/latent-workspace-train-20261203; the compact trajectories and every scored output are in results/. No human-authored note or gold intermediate value was used in either training arm.
