# Official Ouro BBH Boolean premise-edit — causal transfer, no late deficit

**Native qualification PASS, late-deficit hypothesis FAIL.** Actual pinned Ouro-1.4B Base (model SHA manifest matching previous runs), official released BIG-Bench-Hard Boolean expressions dataset and three-shot CoT instructions, matching EleutherAI lm-eval-harness task prompt and regex. One successful scientific GPU job 1481585 on H100, 5m01s allocation,274.094s script, peak6,364,184,576 CUDA bytes. Prior job1481579 stopped before model loading/inference (uv home cache permission error after model SHA checks,21s allocated), technical retry only with scratch UV_CACHE_DIR, exact same locked code, data and plan. Both logs preserved. No credentials, downloads of model, training, or additional GPU jobs.

CPU preflight locked24 pairs from official examples independently truth-checked via whitelisted AST, six each changed/unchanged×original True/False. Literal substitution changes exactly one token and preserves token length. The modified counterparts are interventions, not all themselves official dataset rows. Native full-vocabulary actual cached greedy generation used exact official 3-shot format, bounded512 tokens, actual harness answer extraction and stopping rules (no restricted Yes/No readout; native rationales logged). No outcome-dependent prompt/row selection. Official aggregate BBH71.02% reported by authors is not an assumed per-subtask competence; this panel independently qualifies.

| Native baseline | Original exact | Edited exact | Both exact |
|---|---:|---:|---:|
| All24 | 22/24 | 22/24 | 20/24 |
| Changed truth12 | 10/12 | 10/12 | 8/12 |
| Unchanged truth12 | 12/12 | 12/12 | 12/12 |

First token cache-on/cache-off logits bit-exact (max0), no-op patch full generated token sequence exact across24/24. Conditional native prefill patch copies same-position causal question block from independent edited prompt into the original prompt at after loop1 vs loop3, leaving original token IDs and all prior explicit fewshot context, answer scaffolding and other hidden states unchanged; cache then carries ordinary autoregressive continuation. Both native baseline and donor use exact same four loops, actual answer generation not constrained. Patch applied once during prefill before any answer token. Donor context is different only at one Boolean literal; no generated original answer/rationale has yet appeared in recipient. Earlier loop caches retain original question; later cache may contain modified states, so this is a native mixed-cache premise edit, not an absorbing post-answer-state test.

| Arm | Edited truth on 8/12 changed pairs BOTH native correct | Edited truth all changed12 | Unchanged truth12 |
|---|---:|---:|---:|
| Original/no-op | 0/8 | 2/12 | 12/12 |
| Direct edited restart | 8/8 | 10/12 | 12/12 |
| Early donor, loop1 | **8/8** | 10/12 | 12/12 |
| Late donor, loop3 | **8/8** | 11/12 | 12/12 |
| Late norm-matched donor | **8/8** | 11/12 | 12/12 |
| Late matched-random displacement | 0/8 | 2/12 | 12/12 |

The actual changed pairs eligible by both original/edited independently correct native outcomes (retrospective diagnostic subset registered in advance): indices2,7,10,11,13,14,21,23. All24 remain scored regardless. Late and early both transport revised semantics, random control retains original. No evidence that the last recurrent block cannot use a changed premise at prefill; late donor did not underperform early. This **refutes the broad late-premise-edit deficit hypothesis on this actual pretrained model/task/interface**, not the more specific Kohli completed-answer register phenomenon: Ouro was altered *before generation of an answer*, and its subsequent autoregressive tokens can still reason over modified cache. Different architecture, native state location and time boundary. Cannot conclude universal ability to revise a completed solution, or universally absent latch, or train a stabilization method on these results.

Concrete raw pair2: original `True or ( not ( True ) ) is`, edited `False or ( not ( True ) ) is`; native original decoded True (122 generated tokens), direct edited False (130), exact no-op True (122), early donor False (128), late donor False (130), norm-matched late False (130), matched random True (122). Entire actual generated rationale strings, IDs and parsed result are in `result.json`.

Token-layer accounting logged separately by physical branch: direct original1,585,152; direct edited1,583,424; no-op1,585,152; early1,583,424; late1,590,336; late norm1,590,336; random1,585,152; donor prefill overhead2,446,848; cache parity203,904. Equal 4-loop native/patch architecture but different realized emitted-token lengths and donor overhead, no inference speedup claim. End of task, no more GPU/training; keep scientific conclusion as a boundary rather than post-hoc new prompt.

Source snapshots: `official_boolean_expressions.json` from https://raw.githubusercontent.com/suzgunmirac/BIG-Bench-Hard/main/bbh/boolean_expressions.json, `official_cot.txt` from https://raw.githubusercontent.com/suzgunmirac/BIG-Bench-Hard/main/cot-prompts/boolean_expressions.txt; `harness_task.yaml` and `harness_template.yaml` official https://github.com/EleutherAI/lm-evaluation-harness/tree/main/lm_eval/tasks/bbh/cot_fewshot. Exact content checksums in launch `SHA256SUMS`, preflight and model SHA included. Authors' public model benchmark table https://ouro-llm.github.io/. Remote original `/scratch/memoozd/rrl/frontier-ouro-official-edit-20261203/`.
