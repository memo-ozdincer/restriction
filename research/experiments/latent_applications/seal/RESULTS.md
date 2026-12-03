# Can six query-blind hidden positions stand in for the program?

Ouro-1.4B read an assignment/copy/overwrite program, a fixed six-token comment, then one of four questions. Under causal attention every state of that comment is computed independently of the later question. We changed only which positions the question tokens could attend, at every layer and every recurrent pass. The raw program remained available to all six comment positions. Native inference used the same comment. This experiment used one forward pass per query; no storage or latency advantage was measured.

| Program information available to the question | Individual correct /128 | Changed pairs both right /48 | Preserved pairs both right /16 | Four questions all right /32 |
|---|---:|---:|---:|---:|
| Program and comment | 126 | 46 | 16 | 30 |
| Six comment positions alone | 0 | 0 | 0 | 0 |
| Final comment position alone | 0 | 0 | 0 | 0 |
| Neither | 12 | 0 | 0 | 0 |

The complete block gave bit-identical whole-vocabulary logits across both versions of every input pair, checking that no source path leaked. All arms retained the identical demonstration and the question. Source markers, queries and destination boundaries were verified at the tokenizer level. Native-vs-sealed is out-of-distribution attention surgery. It measures accessibility through this interface on frozen weights.

**What the failures actually said.** Every six-position sealed case emitted the same first token, `Trace`. On eight prespecified continuations we generated further tokens and compared against a normal prompt with the whole source physically absent. All eight sealed continuations matched the omitted-program text through the specific exception, e.g. `NameError: name 'y' is not defined`. With ordinary access on the same two programs, the first answers were 2 and 5. The six hidden positions had seen the source. Their consumer still responded exactly like one reading an undefined variable on these eight examples. We did not test whether an independently trained probe could extract the values. A fixed comment was never trained to serve as program memory.

**Decision.** Cut a frozen untrained comment as a drop-in latent workspace here. A memory training experiment has to give those positions a reason to carry something a future consumer can use, and compete with the same model's explicit note. Preserve the missing-source counterpart as a control: it explains what the model's seemingly arbitrary failures mean. [Registered plans](PLAN.md) · [All outputs](raw.json) · [Generated continuations](continuations.json)

Remote staging at /scratch/memoozd/rrl/latent-sealed-code-20261203. Same pinned bfloat16 Ouro checkpoint as the first causal test, from revision 574fa66cb8bf5abdc979642d01cf2b79b16bfab1. No optimizer or training. Reproduce by staging seal.py/traceback_run.py and the two batch scripts via ssh trillium; run seal.sbatch followed by traceback.sbatch in the same folder. `python summarize.py` checks denominators and computes the table from raw.json. Jobs 1474647 and 1474651, def-zhijing, one H100 each. [Allocation and remote output digests](accounting.txt).
