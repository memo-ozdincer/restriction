# A correct decoded answer can follow a changed premise two loops later

The public **Ouro-1.4B base checkpoint** ran frozen on a Trillium H100. We replayed its actual four shared-stack passes on short Python interpreter transcripts. Two inputs in a pair differ at one numeral; all token positions align. In live cases the changed value is copied and incremented. In matched dead cases the copy is overwritten before the same increment. We scored the top token out of the entire vocabulary. [Registered design](PLAN.md) · [Official checkpoint](https://huggingface.co/ByteDance/Ouro-1.4B/tree/574fa66cb8bf5abdc979642d01cf2b79b16bfab1)

| Native top-one accuracy | Pass 1 | Pass 2 | Pass 3 | Pass 4 |
|---|---:|---:|---:|---:|
| Live, 48 executions | 26 | 48 | 48 | 48 |
| Overwritten, 48 executions | 22 | 48 | 48 | 48 |

After pass two, we swapped hidden states between the two prompts and let both continue for the ordinary remaining two passes. All operations used the same frozen weights. Each row below scores the fourth-pass answer.

| Pass-two intervention | Live, recipient answer | Live, donor answer | Live, other | Overwritten, correct |
|---|---:|---:|---:|---:|
| Native / identity | 48 | 0 | 0 | 48 |
| Swap just the original numeral's token state | 0 | **41** | 7 | 48 |
| Swap every token strictly after the numeral | **41** | 0 | 7 | 48 |
| Swap only the final token state | 41 | 0 | 7 | 48 |
| Match all per-token donor norms, preserve recipient directions | 48 | 0 | 0 | 48 |
| Swap entire state | 0 | 48 | 0 | 48 |

The first interesting pair had inputs 5 and 2, a copy to y, y = y, and print(y + 1). After pass one the answer tokens ranked 6 and 7 first; after pass two they correctly ranked 6 and 3. At this point exchanging the original digit alone made the outputs **3 and 6**. Exchanging the entire suffix, including the correctly decoded answer position, gave **6 and 3**. In the matching overwrite variant y = 4, both outputs stayed 5 under every swap. The source token lies before the consuming instructions and cannot have attended to them. Another pair, original digits 1 and 4 with the same addition, yielded a third answer (4) in one swap direction; partial splices do not guarantee a coherent counterfactual state. Reciprocal source-only and suffix-only swaps are complementary constructions because tokens preceding the edit are bit-identical. Their symmetric counts are mathematically coupled.

**Decision.** The planned test for a correct computation before the answer is decodable at pass two had zero eligible live pairs. The experiment instead identifies an answer already available to the native readout that later execution can revise under a one-token counterfactual. The untouched overwritten cases show that the model can suppress a changed source when the transcript calls for it. The gap concerns execution under conflicting internal evidence; it does not by itself demonstrate renewed attention to the source is necessary on ordinary inputs. [Raw prompts, digit logits, ranks and interventions](output.json.gz) · [Numerical summary](summary.json)

## Sampling and verification

Twenty-four live and 24 matched dead pairs give 96 **directions**. Two source-register names, two offsets and six ordered numeral pairs reuse the same program skeleton and demonstrations. Some numeral combinations recur in reversed order. Counts describe this panel, not independent samples of programs/models or a population estimate. Cross-checks compared the author's native default exit (threshold 1.0), forced fourth-pass exit and direct LM-head readout. All default logits matched the fourth-pass readout for all pairs at the last position. Identity and full-state swaps matched the relevant entire final hidden tensor bitwise on every example. No external tokens, weight updates or reference intermediate states occurred.

## Execution and reproduction

Trillium GPU login **ssh trillium**. Base 42b8f01, dirty tree, experiment scripts staged as named files at /scratch/memoozd/rrl/latent-app-ouro-20261203/. We fetched the official fixed revision's safetensors, Python configuration/model code and tokenizer files into its ouro/ subdirectory. [Model and code hashes](model_sha256.txt). The author's current pinned implementation supports extracting one state per pass. Scratch environment /scratch/memoozd/persona/.venv, Python 3.11.5, Torch 2.8.0+cu128, Transformers 4.57.6, eager attention, BF16, no KV cache, seed 3407. Prompt manifest SHA-256 25e5cbbe6c204cb76007394a695c299aaee2ee0fa82002415838795d9e2a1822. Job 1474638, def-zhijing, debug, trig0036, one H100 80GB, four CPUs, 56 seconds allocated, application 31.28 seconds, CUDA peak 2.92 GB. Exit 0:0. The site rejected the displayed internal partition name debug_s4h before any job was created; user-facing debug accepted the same accelerator request.

Place the pinned files under ouro/ alongside probe.py, submit probe.sbatch using the GPU guide, then execute python3 analyze.py output.json summary.json. The raw result is tracked compressed. No GPU job remains from this pilot. The original Lean-specific local preflight reports missing Ray/CUDA/Lean components. This inference uses the separately verified Trillium Python environment.

## Deleting late access to the premise

We then asked whether the ordinary clean computation needs to consult the premise again. In passes three and four, we suppressed attention to the original numeral from all later queries. A matched control removes a numeral in an earlier demonstration assignment. Both leave the numeral's self-attention enabled and preserve every other key and the causal mask. Through two passes the untouched native state trajectory remained bit-identical. Post-softmax checks on all 24 recurrent layers, all 16 heads, and both late passes found zero remaining weight on every targeted edge. [Follow-up registration](MASK_PLAN.md)

| Source state after pass two | Late key blocked | Live correct /48 | Donor answer /48 | Overwritten correct /48 |
|---|---|---:|---:|---:|
| Original | None | 48 | 0 | 48 |
| Original | Original numeral | **14** | 0 | **48** |
| Original | Earlier demonstration numeral | 48 | 0 | 48 |
| Swapped | None | 0 | 41 | 48 |
| Swapped | Original numeral | 14 | 0 | 48 |
| Swapped | Earlier demonstration numeral | 0 | 47 | 48 |

**Every one of the 34 live errors under the source mask emitted exactly the visible addend.** For the 5-versus-2 input pair with +1, the already-correct second-pass outputs 6 and 3 became **1 and 1** after access to the original numeral closed. Three pairs still solved in both directions; thirteen solved in neither. Critically, the recipient's correct digit still outranked the other member's correct digit in **44/48** directions, and had full-vocabulary rank at most four on all 48. Thus residual evidence and the ability to emit the correct answer have different measured sensitivities. The additive fallback is consistent with loss of the variable contribution; a new experiment with differently rendered operators would be needed to establish an internal zero or a general algorithm.

The source-masked swapped and unswapped answer-position states were exactly equal, a consequence of the disabled causal edges and an implementation check. The unrelated digit control removes a different position in the causal history and has different attention mass. All cases share task syntax. These data support a local mechanistic conclusion: late attention access to the source contributes to ordinary final correctness even when the native readout already gives the correct answer before blocking. They provide no measurement of training improvement or the value of additional loops for harder tasks.

Job 1474644, def-zhijing, debug, trig0001, one H100 80GB, four CPUs, 52 seconds allocated, application 27.67 seconds, completed 0:0. Use mask.sbatch in the same staged directory after producing output.json and verify counts via analyze_mask.py. [Raw evidence](masked.json.gz) · [Counts](mask_summary.json).
