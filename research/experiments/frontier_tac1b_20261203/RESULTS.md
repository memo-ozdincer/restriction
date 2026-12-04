# TAC-1b — cull the general offline negative-gradient superiority claim

**Registered gate FAIL**: signed showed a nontrivial advantage at the looser retention floor, but almost no advantage at the strict floor. The matched-positive arm—not RFT—is the decisive rival. This is a sensitivity test on reused data and test roots, not an independent generalization result.

## All observed checkpoints (every step, 30 arms × 161 checkpoints)

| Broad floor | Arm | Rare q (%) | Actual broad q (%) | LR scale | Step | Cumulative L2 path length |
|---|---|---:|---:|---:|---:|---:|
| 96.8% | Matched positive | 10.6462 | 96.9370 | .6 | 155 | .72126 |
| 96.8% | RFT | 7.6744 | 96.8415 | 1.1 | 29 | .40330 |
| 96.8% | Signed | **16.0922** | 96.8007 | 1.0 | 159 | 1.21133 |
| 97.5% | Matched positive | 5.4998 | 97.5105 | .4 | 160 | .52005 |
| 97.5% | RFT | 4.6525 | 97.5317 | .9 | 29 | .33775 |
| 97.5% | Signed | **6.0999** | 97.5004 | .7 | 100 | .61576 |

At 96.8%, signed beats the strongest control by +5.446 pp, just clears the registered 5 pp effect size. At 97.5%, signed beats positive by +0.600 pp and RFT by +1.447 pp, fails threshold. Hence the **both-floors** advance gate fails. The lower-floor effect remains real on the observed grid. Its signed champion lies very close to the threshold; previous TAC-1a's signed LR1 step160 was 96.7989% and misses the literal 96.8% floor by .0011 pp.

![Observed Pareto frontier](observed_pareto.png)

The curves are envelopes over observed points, not continuous parameter-space frontiers; connecting lines are visual guides. All-step winners are retrospective maxima on the reused test panel, **not a deployable checkpoint selector**.

## Final checkpoint only (step160)

| Broad floor | Matched positive (q %, broad %, scale) | Signed (q %, broad %, scale) | RFT |
|---|---|---|---|
| 96.8% | 10.5256, 96.9014, .6 | 13.4602, 97.2783, .9 | none eligible |
| 97.5% | 5.4998, 97.5105, .4 | 5.3765, 97.6595, .7 | none eligible |

The fixed-final signed advantage falls to 2.93 pp at looser floor and reverses by .12 pp at strict floor. Again, do not select a checkpoint from this table and report it as independent test generalization.

## Raw diagnostic: six purported hero roots

All six TAC-1a roots that signed rescued vs the eligible LR .3 RFT are already rescued by both **same LR1** anchored controls, albeit outside retention floor. Exact q:

| Root | Signed LR1 | Positive LR1 | RFT LR1 |
|---:|---:|---:|---:|
| 9511 | .999988 | 1.000000 | 1.000000 |
| 9512 | .999988 | 1.000000 | 1.000000 |
| 14602 | 1.000000 | .992101 | .996914 |
| 14603 | 1.000000 | .992101 | .996914 |
| 14747 | .996544 | .999992 | .999700 |
| 14326 | .999712 | .919772 | .999717 |

This refutes unique capability acquisition from those six observations. The difference observed was retention given acquisition, not a signed-only set of newly learnable roots. The larger signed cumulative update path length at loose floor is descriptive (sum of measured stepwise weight-delta L2 norms, not net displacement or norm-matched comparison); no conclusion about Adam momentum inflation.

## Provenance

Trillium CPU job 3014408 completed 1m56s on tri0006, one allocated 192-CPU node (30 independent single-thread workers), account def-zhijing. Same frozen source bank as TAC-1a: 327,680 proposals, 214,498 valid hits, zero new proposals. Verified source and input hashes before launch. Exact same bank/anchor arrays reproduced independently. All six shared-LR anchored runs (.3 and 1) have **bitwise-identical final weights**, identical per-step original training history, and identical original evaluation checkpoints compared to TAC-1a. New evaluation computes exact native shortest-hit q over all 20,160 states and 91 rare roots for **every step**, including frozen step0. 

Artifacts: `all_points.csv` is the 4,830-point table. `all_step_diagnostics.npz` compactly preserves every root q for test/hard_train/gold and every aggregate native diagnostic, per-step training competence, gradients and actual parameter update norms (archive.py reproduces it). `summary.json` has exact champions. Raw JSON reports/final checkpoints stay locally under results/ and remotely at /scratch/memoozd/rrl/frontier-tac1b-20261203/results with recorded per-file checksums, not required for the compact evidence. Frozen bank source is TAC-1a's tracked bank. No additional runs authorized.

**Decision:** cull the claim that offline signed gradient robustly outperforms matched-positive anchored replay at high retention across these predeclared thresholds. Preserve lower-floor result and raw data; this is not evidence against online failure-conditioned search or conditional sampling itself. No new Lean RL training justified by this offline mechanism gate.
