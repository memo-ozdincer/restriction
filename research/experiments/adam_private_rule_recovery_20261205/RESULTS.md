# Private-rule recovery on Trillium H100 — registered test failed, 0/4

Four models mastered different privately assigned A instruction meanings, then received the same B-only training. At the first qualifying checkpoint (B update 50 in all four), every lineage changed from **100% A, 0% B to 0% A, 100% B** on the separate depth-5 qualification set. Joint models trained only on homogeneous programs and two-parent executors combining old A with late B both solved **100%** of every untouched A, B, AB, BA and BAB family at depths 6 and 9. The task and native interface support the desired compositions.

**Blind, assignment-invariant cancellation practice restored none of the four private algorithms to the registered standard.** It preserved B exactly, and its per-lineage exact rates equaled both the entropy baseline and the corresponding never-A blind control in all 40 untouched lineage × depth × family comparisons. These are identical exact rates; raw per-program prediction identity was not stored. On the additional AB disagreement bank, the blind rule had zero history-specific advantage; all 24 lineage assignments tied.

Each cell gives whole-program exact counts out of 1,024 lineage–program evaluations. The four histories share the same test inputs and initialization; these are descriptive counts. AB executes A before B. Each answer must map all eight registers correctly.

| Depth and stage | A | B | AB | BA | BAB |
|---|---:|---:|---:|---:|---:|
| 6, damaged | 89 | 1,024 | 0 | 0 | 267 |
| 6, blind repair | 91 | 1,024 | 0 | 0 | 272 |
| 6, ordinary entropy | 91 | 1,024 | 0 | 0 | 272 |
| 6, matched labeled repair | 112 | 1,024 | 315 | 313 | 496 |
| 9, damaged | 0 | 1,024 | 115 | 0 | 0 |
| 9, blind repair | 0 | 1,024 | 118 | 0 | 0 |
| 9, ordinary entropy | 0 | 1,024 | 118 | 0 | 0 |
| 9, matched labeled repair | 51 | 1,024 | 231 | 152 | 340 |

The single-model dictionary-based estimator chose **code 11 for every lineage**, while the private assignments were 18, 6, 8, 16. This wrong assignment nevertheless solved some held-out mixed programs because different operation sequences can implement the same output permutation. Mixed improvements by themselves would be misleading. Labeled replay made the true code uniquely preferred in each lineage on the disagreement test, although its restricted rank-4 correction restored few full A-only programs at depth nine. A supervised small adapter is an information-privileged comparator, not a capacity upper bound. All registered interpolation points and per-arm results are in the summary. The rank-4 adapter, tied shared neural operator family and strong overwrite regime limit generalization. A sequential matrix-product executor is supplied; its acquisition was never at issue.

## Privileged retrospective evidence of historical information

The four equal dictionary argmaxes motivated a separate question recorded before computing the ranks in [AUDIT.md](AUDIT.md). The correct assignment ranks were **8, 5, 14, 4 out of 24** under uncentered per-model scores. Subtracting each candidate's cohort-mean likelihood improved them to 4, 3, 6, 3; no per-model winner was correct. Yet among the **24 ways of assigning these four known historical codes to these four checkpoints**, the true global assignment uniquely maximized summed late-model log likelihood (permutation upper tail 1/24). This post-result comparison uses the four known candidate identities, a one-of-each constraint and access to the whole cohort. It affords forensic attribution in this closed set; it provides no native ability to execute the old computation. See [rank_audit.json](rank_audit.json).

**Decision:** archive this blind cancellation-based repair for the tested sequential overwrite. The prior claim that current-only rule recovery could restore A while preserving B failed the native and attribution gates. The small positive cohort audit does not warrant a new optimizer sweep or population claim. A new intervention would need to predict how a surviving trace becomes executable without the privileged group constraints.

## Reproducibility and accounting

- Hypothesis, family splits, checkpoint gates and budget were registered in [PLAN.md](PLAN.md) before submission. Constants, seeds, schemas/assignments and recorded counters are in [result.json](result.json) and [run.py](run.py). Fixed seed 20261205, common initialization 7511. Each training stream reset Adam at the stage boundary. GPU FP32 (TF32 disabled), PyTorch 2.8.0+cu128. The training/assay verifier was cross-checked by reversing independent literal instruction traces for 64 mixed programs per lineage. No model selection used mixed confirmation outputs.
- Trillium job **1488951**, def-zhijing, 1 × NVIDIA H100 80GB, 4 CPUs. Slurm 41 s and exit 0 (0.0114 allocated GPU-hours), Python 23.04 s. See [scheduler log](scheduler.txt). Two output hashes independently verified after rsync. Remote run directory: `/scratch/memoozd/rrl/adam-private-rule-20261205`.
- 10,080 optimizer updates, 1,290,240 sampled training-program slots (some arms share examples by design). [result.json](result.json) gives the per-arm training and standard score-panel counts; the separate disagreement assay and inverse verifier are additional work included in wall time. All support zero-shot whole-program native evaluation at fixed depths; no proposals, Lean verification, blocklist or pass@N sampling. Generated train/qualification/eval banks are deterministically defined by generator and seeds in the hashed source; no standalone source dataset. Source code and registered plan SHA-256 in [source.sha256](source.sha256); motivating inputs in [witness.sha256](witness.sha256).
- Compact model states preserved in `model_states.pt.gz` (207 KiB). Decompress to reconstruct `states.pt` with SHA-256 `3b1b7bdcc7cdb33c063575d7a53f81a8586e63d71d1cffaf0f18088f91100877`. Includes historical, late, joint and repaired state dictionaries. Neutral-control metrics are retained but its weights were not exported. Result and original checkpoint hashes in [outputs.sha256](outputs.sha256). Rerun `python3 analyze.py` and `python3 rank_audit.py` against the compact raw scores. [summary.json](summary.json) records native gates and history permutations. No general deployment or frontier-registry promotion.
