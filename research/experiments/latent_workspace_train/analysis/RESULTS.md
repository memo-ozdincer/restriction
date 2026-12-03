# Independent verifier and paired training analysis

Each of the 416 stored program pairs passed an independent AST evaluator. The family fingerprint records statement order, register dependencies, input mutation position and assignment type, quotienting register names and literal values. Train comprises 384 cases across 169 distinct families; six development and 26 test families are all unique and structurally disjoint from train and one another. Seventeen test edits change one final register and nine change two. No case leaves the input register itself changed at the end. [Split inventory](split_audit.json)

| Training | Test access | Native correct /312 | Changed native pairs both correct /70 | All six native answers correct /52 programs | New +2 pairs both correct /35 |
|---|---|---:|---:|---:|---:|
| Base | Full | 192 | 7 | 6 | 2 |
| Ordinary | Full | 307 | **69** | **48** | **29** |
| Sealed | Full | 155 | 2 | 2 | 0 |
| Base | Sealed | 19 | 0 | 0 | 0 |
| Ordinary | Sealed | 24 | 0 | 0 | 0 |
| Sealed | Sealed | 67 | 0 | 0 | 0 |

On the same source-visible changed pairs, 67 were ordinary-only wins, two were shared successes and one was a shared miss. Under sealed visibility, neither policy solved any pair. The formal difference of training-arm differences across access modes is +67/70 when defined as sealed test minus source-visible test. It arises entirely from deterioration of source-visible performance after sealed training. The ten held-out 5–6-operation families give the ordinary learner 27 of 28 native changed pairs with source. The sealed learner gets two with source and zero under a seal. These are single-training-seed comparisons. [Every endpoint and signed witness](summary.json)

**Trace.** At test family 0 the program copies x into z, copies y into x, and overwrites x again. The two initial values x=7 and x=6 should survive in z. Under the seal the trained responder emits 1 for z in both. Across native test questions it emitted 2 in 235/312 responses. A query-only baseline fitted to train register marginals scores 58/312 single answers and zero changed pairs without reading any program. Meanwhile the ordinary learner's one native pair miss is test family 18: z=x; y=z; z=y; x=3; x=3. For z+1, it emits 4 instead of 8 in the x=7 member and correctly emits 5 in the x=4 member. Every one of the 70 changed pairs altered the ordinary model's greedy output.

**Reward access.** We recomputed each reward directly from the actual sampled token IDs, checked the exact query stream across arms, and compared with the logged probability of the correct token. Ordinary training got 46,508/49,152 rewards across 119 mixed groups and 46 updates with nonzero sample contrast. Sealed got 6,949/49,152 across **1,458 mixed groups** and all 192 updates, close to the 6,964 rewards expected from the recorded policies. At the pre-update 64-query gate ordinary and sealed had 55 and 44 mixed groups respectively. The restricted interface had ample sampled reward variation. This says little about whether those gradients transmitted the specific source difference. [Full rollout counts](support.json)

**Blind check.** All trained endpoint blind edited twins had identical top word and digit. In the frozen base, 12 blind edited query pairs differed across development/test combined. Every discrepant pair was evaluated in separate batches. This measurement establishes a failure of exact invariance in the batched baseline. It cannot discriminate a small numerical batching effect from a source path. A repeat with both edited twins and a duplicate in the same batch, with fixed positions and padding, can distinguish these. Raw single-slot improvements under the seal alone are insufficient evidence of learned counterfactual sensitivity.

Run summarize.py and rollouts.py with --data pointing to the parent experiment, --results to its results directory and --output to a JSON path. Both use standard-library Python. All calculations retained the fixed final checkpoint; no benchmark answer was used in either training stream.
