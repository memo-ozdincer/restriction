# W3 expected best-of-8 objective — no advance

Eight matched conditions from actual GL8 AlphaCNOT source. Fresh 200 held-out targets, exact same 1,024 source training roots and 8,192 proposals per train arm, identical draw digest. Max score across eight with leave-one-out max baseline; mean score with leave-one-out mean baseline; original standardized compiled cost and frozen. All raw/compiled paths and serialized advantages independently audited. All K8 selected circuits verify.

| Arm | LR factor | K1 | K4 | K8 | K50 | Nonzero training proposal advantage |
|---|---:|---:|---:|---:|---:|---:|
| Frozen | — | 23.790 | 19.050 |18.605|17.785|—|
| Standard compiled GRPO |1|22.620|19.125|18.670|17.780|7498|
| Mean leave-one-out |.3|24.130|19.100|18.665|17.775|7501|
| Mean leave-one-out |1|23.050|19.110|**18.580**|17.745|7545|
| Mean leave-one-out |3|41.485|19.465|18.890|17.825|7658|
| Max leave-one-out |.3|23.035|19.130|18.640|17.775|387|
| Max leave-one-out |1|24.790|19.150|18.590|17.815|383|
| Max leave-one-out |3|44.645|20.120|18.995|17.925|447|

All values mean compiled gate count (failure=100). Fixed K8 gate fails all three max arms: best18.590 improves frozen by .015 only and loses to mean18.580. At max LR1 paired K8 vs frozen51 shorter /100 tie /49 longer; LR3 36/79/85. No additional inference wall race needed on failed quality gate. K8 measured concurrent warm ~.98–1.05s; not a same-host sequential speed comparison. No further tuning.

Mechanistic raw outcome: max-objective advantage is nonzero on only 383–447/8192 physical proposals versus ~7500/8192 in the matched mean objective. This is expected for a best-of-K objective with exact ties—only unique winners can beat the leave-one-out maximum. Backward active decisions 8,933 at max LR1 vs178,963 mean LR1, observed train wall 6.06s vs13.99s. At large LR both objectives severely reduce K1 but neither improves K8 quality. It is not evidence that structural diversity collapsed, and cheaper backprop alone does not imply an inference win. This specific best-of-eight estimator and rollout envelope fail; no blanket claim against all portfolio objectives.

CPU Trillium job3014484, def-zhijing compute, 192 allocated CPUs, completed32s (1.707 allocated CPU-hours). 8 parallel 8-thread processes. Exact hash source and output manifests, independent verifier, raw reports and per-root endpoints. Final weights and source duplicate weight NPZ are retained locally and scratch /scratch/memoozd/rrl/paper1-portfolio-objective-20261203, not committed; source weights byte-identical to existing archived model. Operational prepare path failure before submission documented, no outcome-based fix.
