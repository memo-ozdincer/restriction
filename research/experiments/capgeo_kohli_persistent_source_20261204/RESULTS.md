# Frozen Kohli: persistent replacement of every other native state fails to reopen late PAD answer
On the exact F43 retained 144 prompts (142 native correct), 94 qualified original-correct changing-semantic rows. Author checkpoint and source hash verified, prior all-loop greedy exact reproduced, no-op logits bit-identical.

| Arm | Factual exact /144 | Donor-conditioned changed /94 |
|---|---:|---:|
| Native |142|0|
| Loop2 prefix single replacement |0|90|
| Loop8 prefix single replacement |142|0|
| Loop8–16 repeated age-matched donor prefix |142|0|
| Loop8–16 repeated same-meaning donor prefix |142|0|
| Loop8–16 repeated age-matched replacement of all 49 non-final slots |142|0|
| Loop8–16 repeated changed-token embedding delta injection |142|0|
| Exact no-op |142|0|

The assisted all-slot donor intervention reintroduces every non-PAD hidden row from the separately computed new-input donor before each following loop. It still cannot change the old PAD answer at all on any qualified case. Thus one-shot stale-prefix regeneration alone cannot explain the old failure. Persistent native changed-context evidence does not suffice once the PAD has committed; this does not establish formal attraction basin or generality across architectures. The artificial embedding-delta injection uses a model not trained for recall, so not a fair comparison to an input-recall architecture. Native causal masking means donor prefix information remains available; patching all other slots includes computationally expensive donor answer-relevant state and is not an efficient inference algorithm.

Local MPS, 63.54s, no training, raw logits/probabilities and PAD norm/donor-distance traces in result.json. Each arm uses 144×50×16×4 token-layer applications; source hashes and experiment plan retained. No calibration sweep.
