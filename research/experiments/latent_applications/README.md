# Where recurrent computation could matter in a language model

Memo, verbatim:

> Alright. with subagents, consider the most important applications, to looped transformers or latent reasoning in LLMs please. you can use GPUs from ssh trillium. This will require much more substantially beautiful design.
>
> save this, also give it to trillium workers if they need it.
>
> ssh trillium to get to gpus

GPU workers use the [Trillium GPU access note](../../../cluster/TRILLIUM_GPU_QUICKSTART.md). The archived pointer checkpoint and the language model have different interfaces. Evidence for a four-hop table reader is not evidence for a pretrained LM.

## Applications and tests

1. **Reuse a computation across later questions about a program.** Compare answering several independently revealed queries from one computed program prefix with independently processing each query. Evaluate exact outputs on paired programs differing by a single state change. Vary whether the change is still live at the queried output or has been overwritten. Commit the shared state before revealing which question will be asked. Count actual block-token work, KV bytes and final accuracy, including ordinary KV-cached answer generation. A useful result is reusable state at an advantageous accuracy/cost frontier. [Independent design and literature challenge](critic/)
2. **Identify when a latent answer is safe to use as an operand.** Freeze a recurrent state and pass it to many fresh downstream operations whose responses depend bijectively on the operand. Independent operations can identify what symbol it behaves like. Compare continuing from the native state and re-encoding its own displayed answer. [Loop experiment](loop/)
3. **Find terminal successes that consolidate across equivalent problems.** Use a deterministic verifier, compare independent renderings with the same answer before and after each native optimizer update. Control for output-token identity and non-equivalent tasks. For a shared block, separate gradients from each call and check signed transfer. [Measured gradient experiment](credit/RESULTS.md)

The pretrained GPU experiment begins with the causal prerequisite for application 1: after changing a single program token, where and when does the change become usable for the final answer? This intermediate-state patch is an evaluation operation, with no teacher trace or intermediate training objective. [GPU plan and artifacts](llm/)

## Decisions after the GPU runs

**Prioritize preparation for questions chosen later.** The three-register benchmark separates errors in computing a reusable state from errors in using it. Ouro answered all 288 queries from the correct register note. Its own query-blind note solved all six questions on 13/48 program renderings and versions, versus 6/48 with ordinary cached source. Individual answers were 190/288 versus 192/288. Which objective is relevant depends on whether the application needs one answer or a consistent set. Twelve source families supply these correlated measurements. A structured note is a serious baseline. [Late-query experiment](late_query/) · [Training design and stop rules](TRAINING_DESIGN.md)

**A readable answer can still depend on rereading its premise.** After two of four passes, the native model already predicted every live answer. Removing access to only the source numeral in the remaining two passes cut final correctness from 48/48 to 14/48. All 34 mistakes returned the addend alone. The original correct digit still outranked the counterfactual digit in 44/48 directions. [Two causal experiments on Ouro](llm/RESULTS.md)

**Cut passive compression through an ordinary comment.** With full access the same model answered 126/128 questions about short programs. With only six query-blind comment positions carrying information from the source it emitted the token Trace on all 128. The eight continued answers reproduced exactly the variable-specific NameError from the corresponding physically omitted programs. This benchmark tests a particular frozen interface. It does not establish that trained slots will also fail, nor that every latent representation lacks the values. [Sealed-source experiment](seal/RESULTS.md)

**Cut the seven-assignment arithmetic panel as a first competence test.** Full source gave 0/192 changed counterfactual pairs both correct. Even exact final registers yielded only 33/192. [Native competence and control](gate/RESULTS.md)

**Training remains open.** The GPU pilots were frozen-model inference. They make a specific next training experiment possible: reveal an unpredictable future query only after preparation, reward its exact final answer, allow the model to decide what to store, and compare both full and sealed-source transfer against native cached inference and the same model's actual text notes at measured budgets. The finite controls and GPU jobs have not demonstrated a trained improvement or a practical speedup.
