# Does a terminal reward transfer to the same operation under different names?

We used the archived static pointer Transformer's shared block after native terminal RL (seed 42, t600). Each of 96 four-hop pointer problems has an exactly isomorphic counterpart that preserves both the starting symbol and the answer. We computed the gradient of the terminal answer log probability with respect to each of four uses of the same weights. Applying their sum gives the single-success, positive-advantage SGD direction for the block. This measures local transfer without changing the saved model.

| Counterpart | Cases where the source direction lowers the counterpart's correct-answer probability | Median gradient cosine |
|---|---:|---:|
| Reverse memory row order only | 0/96 | 1.000 |
| Rename internal symbols, same start and answer | 10/96 | 0.207 |
| Independent second rename | 9/96 | 0.204 |
| Change the cycle structure, same start, answer and symbol set | 12/96 | 0.109 |

Eight of the ten adverse first-renaming transfers had a correct greedy answer on both trajectories. The same source can send a harmful update even across successful reasoning traces. The correct-answer derivative can be tiny in already-saturated cases. The counts describe a single checkpoint and correlated counterparts. The comparisons establish neither a difference in population rates nor changes in greedy success after realistic training.

**Trace 12.** Start 13. Follow 13→8→1→6→9, or the isomorphic 13→10→6→1→9. Correct-answer probabilities are about .9993 and 5.2e-8 before the perturbation. Per unit step in the normalized source gradient direction, the two log probabilities have slopes +.022 and −4.898. A symmetric finite difference in the actual tied weights gave −4.8977325 on the renamed case. Thus this update reinforces the already-correct encoding and locally makes the missed answer even less accessible in its counterpart.

**Control on the role of tying.** Separate the dot product of gradients into contributions from the same call position and all cross-position terms. In the first rename panel, ignoring cross-position terms would leave 13 adverse slopes, versus 10 for the tied sum. Tying switches two slopes from positive to negative and five from negative to positive. Simply giving each pass its own parameters has little support here. This is a first-order diagnostic at identical parameter values; training a distinct untied model can yield other behavior.

**Decision.** Keep cross-rendering credit transfer as an endpoint for an outcome-reward language-model experiment. Pair it with native policy changes after a real optimizer step and verification of every final response. Cut a special claim that weight tying explains the failures. The stored matrices also allow inspection of all native and control cases, including negative cases that disagreed in native competence. [Raw data](raw.json) · [Registration and pre-run isomorphism correction](PLAN.md)

Base f2e25e8 and dirty tree, local CPU, PyTorch version, weights SHA, wall time and seed in raw.json. The differentiation and finite difference use FP64 copies of the released FP32 weights. The published model forward routine and hash-checked checkpoint supply the native computation. No optimizer, sampling or training was run. Run python audit.py in a PyTorch and NumPy environment.
