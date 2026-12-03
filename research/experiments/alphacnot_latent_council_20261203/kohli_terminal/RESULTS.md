# Published Kohli terminal-reward continuation
Job3008049 completed 4m14s exit0. Both source smoke49/50. Exact same official roots, 64 updates, 2048 groups, 16384 answer proposals per arm, fixed loop schedule, release Adam moments, FP32 deterministic CPU. Sampled terminal reward vs exact marginal expected terminal reward; distinct loss scaling so not controlled variance-only causal comparison. Independent verification of all training labels relative to official bank, recorded rewards and advantages, matching root/loop streams and heldout rows; labels independently verified in prior source audit. No test training.

Sampled 91 mixed groups (4.44%), **0 immediate loss of native rewarded correct probability**, mean on mixed +.02623. Exact branch 97 sampled diagnostic mixed groups; two immediate correct-prob losses (sample diagnostics not actual credit), +.01445 mean. Original prereg gate did not qualify native-loss attribution; no witness.pt and no replay for positive-credit event.

| 13–19-hop /140 | Ever correct in 1..32 | At16 | At32 | Previously ever-correct lost | New ever-correct |
|---|---:|---:|---:|---:|---:|
| Frozen | 102 | 97 | 80 | 0 | 0 |
| Sampled terminal RL | 83 | 81 | 68 | 29 | 10 |
| Exact marginal | 87 | 83 | 68 | 27 | 12 |

Both lose 22 common formerly ever-correct cases, including official index613, 14-hop target119, p16 .99817→.00188/.00168. These losses occur even under exact expected reward, so answer-sampling noise is not necessary; no demonstration that shared recurrence specifically caused degradation. Easier native2–11 final correct at16 199/196/198; 12-hop 49/46/46. Larger harder groups see a few newfound cases, all-band metrics in verified.json. Heldout already used in prior project test, not new independent confirmation. New registered posthoc causal replay followup job3010763 (no new training) tracks one preselected common witness from archived actual updates. No other scales.
