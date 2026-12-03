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
