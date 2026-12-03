# A generated register note can rescue one program and commit the model to a wrong state on another

Frozen ByteDance/Ouro-1.4B received two to four Python copies or overwrites, six later questions and no intermediate labels. A blind note was generated once by greedy decoding the first line of print(x, y, z) before revealing any of the six queries. All 48 lines were parseable. Thirteen contained the exact three register values. The question grammar comprises each register by itself and each register plus one. Twelve independent program families yielded 48 source versions through an edit and a consistent renaming.

| Query input | Exact slots / 288 | All six queries / 48 | Both edited versions correct on changed register, direct / 28 | Both correct on preserved register, direct / 44 |
|---|---:|---:|---:|---:|
| Ordinary cached program | 192 | 6 | 2 | 42 |
| Model's explicit note only | 190 | 13 | 6 | 37 |
| Program and its generated note | 192 | 13 | 6 | 37 |
| Exact register note | 288 | 48 | 28 | 44 |

On changed-register +1 queries, direct program, self-note, both, and oracle achieved 5, 6, 6, and 28 jointly correct pairs out of 28. All six questions on one source share its generated note and cache. Full-suite success can rise simply because errors become correlated; mean exact answers show no general improvement. Across 144 source-pair/query comparisons the note gained ten and lost ten for both-versions-correct. [Complete subgroup counts](summary.json)

**The copied value can survive a subsequent overwrite.** In family 3, the two programs initialize x to either 1 or 7. Both then execute `y = x; x = 7`. Asked for y, the cached source produces 7 in both worlds. Before the question, the model generates notes `7 1 2` and `7 7 2`. Given either note, it returns the correct version-specific y. This is an actual rescue of a distinction that matters after an overwrite.

**Preparation can also destroy the distinction.** In family 7 the programs initialize x to 4 or 6, y to 1 and z to 5. Both execute `z = x; x = y; x = y`. Their true final z is 4 or 6. The original program yields the same wrong answer 1 in both worlds. The notes both read `1 1 5`, and the resulting answer is always 5, including when the unmodified source remains visible. More broadly, 287/288 answers from the note and 285/288 from the source plus note agree with the result of applying the query to the *model's own three reported numbers*, right or wrong. A chance-correct query is weaker evidence of execution than these edited pairs.

**Decision.** Keep the workload as a positive control for latent preparation: with the correct state summary this frozen model answers every query. Any opaque preparation must now beat a viable explicit baseline on the same counterfactual families and matched resource budget, with a disjoint panel. The generator and three-number note template reveal the state schema; this run contains no training and supplies no evidence that the model independently discovered a schema, that notes improve throughput, or that this behavior generalizes to ordinary code.

## Reproduction and checks

The frozen model revision was 574fa66cb8bf5abdc979642d01cf2b79b16bfab1, sourced from the earlier staged model inventory. Job 1474653 ran on one NVIDIA H100 80GB HBM3 on trig0032, def-zhijing/debug, for 69 scheduler seconds; the script took 53.87 seconds. PyTorch 2.8.0+cu128, Transformers 4.57.6, eager attention, BF16. The registration and workload started on local base d09b080 with unrelated changes in the shared working tree. Each source prefix was computed once and its native layer-and-loop KV cache forked across questions. This check measures answers. It does not estimate serving latency. All 1,152 token sequences exactly match canonical full-prompt tokenization. Eight prespecified cached-versus-monolithic checks matched the top token in every case, with maximum digit logit difference 0.1875 in BF16/batched execution.

The initial job 1474649 exited before scoring any case due to the installed mask builder/cached suffix shape mismatch. The corrected script provides an ordinary full causal mask on cached calls; monolithic checks use the stock mask builder. The debug account rejected two submit attempts while other jobs held the slot, without creating allocations. We retained the model, cases, sampling and scoring throughout. The workers use `ssh trillium`; run directory `/scratch/memoozd/rrl/late-query-ouro-20261203`. Run fixtures.py to regenerate data, run run.sbatch, and run analyze.py on retrieved raw.json.gz. [Plan](PLAN.md) · [Weights inventory](../llm/model_sha256.txt) · [Input checksums](staged.sha256) · [Scheduler and output checksum](accounting.txt) · [Every note and answer](raw.json.gz)
