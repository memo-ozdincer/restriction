# Guarded full-attention execution pilot — native acquisition gate failed

Registered [PLAN](PLAN.md); standalone [training and exact verifier](run.py), [batch script](sweep.sbatch), [RL results](rl_results.json), [CE results](ce_results.json), [raw RL](rl_raw.json.gz), [raw CE](ce_raw.json.gz), [independent local audit](audit.py)/[output](audit.txt). Trillium CPU job **3007475**, `def-zhijing`, `compute`, 27s elapsed, 192 allocated CPUs, `COMPLETED 0:0`; actually two single-thread PyTorch arm processes, one CPU node, no GPU. Scratch `/scratch/memoozd/rrl/frontier-guarded-20261202`, preexisting `noise-external-dnar-20261130/.venv`, torch 2.14.1/numpy2.4.2. Exact source/result SHA256 verified after transfer. Source commit/dirtiness, logs and scheduler evidence retained. Both arms used identical initialization digest, random task sequence, width32/12994 parameters, four full attention calls, no graph mask or adjacency. Every record can update and cross-attend. Same native final target; CE is an acquisition control rather than comparable supervision-free method. Independently interpreted graph test uses actual shuffled node ID/opcode records. Every frozen panel item was checked against that interpreter; independent local NumPy audit then recomputed all terminal values, argmaxes, first-four-vs-first-eight correspondence and raw summary counts exactly. No training expansion.

## Actual acquisition progress determines interpretation

Qualification bank fixed independent n512 generated with balanced class distribution; finite draw label majority .54492. Native score / mean correct probability:

| Arm | Initial | 100 steps | 250 steps | 250 shallow | 250 deep |
|---|---|---|---|---:|---:|
| RL | .5293/.5050 | .4551/.4566 | .4551/.4577 | .4743 | .4363 |
| CE | .5293/.5050 | .5449/.5021 | .5547/.5022 | .6640 | .4479 |

Registered gate demanded `greedy>.56 OR mean correct probability>.53` after250. **Both stopped at 250**. RL 128000 terminal proposals, 64573 positives, 4372 mixed groups /16000 training contexts; CE 16000 target examples, no sampled proposals. Both used 16000 fresh input instances/model traces and same backward budget, but RL samples 8 labels per trace, not identical sample budgets. Independent row-permutation initialization sanity maximum logit difference 2.98e-7. Arm elapsed diagnostics-inclusive 8.47/8.44 seconds. RL model outputs 1 for every single item at every tick across native and longer frozen panels; no learned gate execution. Its raw exhaustive deep score .6875 (native) reflects the natural NAND chain output imbalance on **exhaustive** bit assignments, not the prespecified balanced training distribution or competence. A higher apparent exhaustive score is simply the constant policy hitting the majority.

## Raw data: partial shallow-looking behavior is not conditional execution

CE's native exhaustive branch output accuracy tick 1/2/3/4 is shallow .616/.641/.660/.641, deep .401/.445/.488/.509. Extending same checkpoint to tick8 gives shallow .593 deep .623; not evidence of useful short-circuiting because CE neither reliably evaluates even the simple shallow branch nor the deep branch. **Zero contexts** have exact all-variant shallow correctness for both shallow literal values, or all-variant deep correctness for both shallow values; zero contexts have joint branch competence. Native h4 opposite-value flips: 94/512 pairs both correct at final tick, 20/512 already durably correct from tick1. Opposite pairs are controlled flips on exactly the same records/IDs/row order, not aggregate comparisons. But these are sparse apparent successes in a generally incompetent model and do not license inference about execution timing.

A raw native case from fixed context0, shallow literal0, deep bits `[0,0,1,1]` (chain output 1), branch order swap0, node IDs `[10,1,2,9,28,24,23,31,14,30]`. Identical encoded rows except selector literal:

| Selected branch | Exact output | Model readouts at ticks1..8 |
|---|---:|---|
| Shallow | 0 | `0 0 0 0 0 0 0 1` |
| Deep | 1 | `0 0 0 1 1 1 1 1` |

The apparent short-circuit at tick4 is exactly what we hoped to find—but it disappears with additional compute on the shallow control. Root logit0-minus-logit1 on shallow path declines from +.3522 (tick1) to +.0784 (tick4), +.0053 (tick7), then -.0090 (tick8). Under selector flip the root's margin becomes -.0161 by tick4 and stays negative. This demonstrates selector sensitivity on an individual weakly competent trace, **not** acquired conditional computation. The exhaustive all-variant gate correctly rejects any conclusion from this illustrative cherry-pick. No one should cite early/shallow versus late/deep accuracy without the native competency controls.

## Decision and next discriminating experiment

This is an acquisition failure in ONE small architecture/task/training-budget setting. It does not establish general full-attention recurrences cannot learn conditional program execution. Do not spend additional compute merely to improve these unsatisfactory scores; the qualification stopping rule was followed. It is scientifically more useful to separate two hypotheses before another full conditional trial:

- **Primitive acquisition:** model fails ordinary lookup and primitive NAND even when asked the result of a standalone tiny program, before conditional composition. A fresh experiment can give the same native record encoder/full-attention recurrence ordinary independent small LIT/NAND/SELECT tasks varying query root and branch shape, terminal rewards only. Prespecify exact exhaustive primitive qualification and compare simple-select (two literal children) vs simple-chain NAND. If primitive failure, investigate operand lookup/configuration, not conditional liveness.
- **Conditional composition:** if primitives are individually solved on fresh records, require activated branch and irrelevant branch independence on mixed guarded graphs; keep exact final verifier, no intermediate supervision. One paired primitive-competent vs full-task-naive arm could distinguish acquisition starvation from genuinely incompatible local operations rather than merely a longer scaling attempt. Verify primitive and full task native competence before any per-tick conclusions. This is a new hypothesis-driven experiment (not a claimed new primitive curriculum algorithm), and not launched here.

**No new training mechanism, no GPU.** The result narrows the immediate frontier: the attractive underlying environment is only informative once its native primitive execution is acquired. Preserve the raw failure and the positive/negative paired controls instead of chasing impressive aggregate scores.
