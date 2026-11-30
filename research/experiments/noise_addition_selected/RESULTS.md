# Selected full-addition continuation: results

The predeclared panel forks a single successfully learned seed43
checkpoint into three paired suffix streams. Results support a conditional
mechanism claim about this checkpoint, not a population frequency estimate
or an independent four-seed replication.

Independent local replay (`independent_replay.py`) verified all 12 final
policies across 144 width/kind/tick panels. It independently reconstructs
integer sums using Python arbitrary precision and cross-checks sampled
and greedy outputs. All integer counts agreed, maximum floating probability
discrepancy 4.22e-7 across Trillium and Mac. Initial model+Adam hash,
paired RNG hashes and task streams, width counts, and actual node-tick
budgets agree within each stream.

## Full-word primary outcome

Mean exact sampled-word success probability (%) across three continuations,
clean inference, uniform independent binary operands and carry-in. Width5
is training maximum; all longer inputs are out-of-distribution.

| Condition | Width5 / 6 ticks | Width8 / 12 ticks | Width16 / 32 ticks | Width32 / 64 ticks |
|---|---:|---:|---:|---:|
| Common checkpoint | 97.24 | 49.57 | 9.88 | 1.15 |
| Ordinary continuation | 98.87 | 23.23 | 1.69 | 0.06 |
| Hidden noise .1 | 99.16 | 46.99 | 5.34 | 0.26 |
| Hidden noise .3 | 98.96 | 99.97 | 99.94 | 99.88 |
| Calibrated logit noise | 98.19 | 98.81 | 95.38 | 87.57 |

At width32, greedy whole-word success: ordinary 1/1536, .1 noise 4/1536,
.3 noise 1536/1536, logit 1345/1536. The .3 effect occurs across all
three paired streams. Native exact accuracy essentially preserved.
Mean per-bit and carry accuracy on width32 uniform inputs are ~100%
under .3 noise; ordinary mean bit 58.33%, carry 51.18%. Logit noise
also develops strong partial generalization: mean bit99.58%, carry99.93%.
This distinguishes an especially robust hidden-noise algorithm from a
more general exploration/regularization effect also accessible to
action noise.

Important mechanistic contrast: ordinary continuation succeeds on
width32 all-propagate inputs (99.14% exact; .3 noise97.19%). So the
major advantage on independently random operands cannot be explained
merely by longer propagation of an initial carry; it also preserves
the correct local overwrite and sum computations in mixed inputs.

## Frozen longer-width diagnostic

After observing the preceding result, the registered
[FROZEN_LONG_WIDTH_PLAN](FROZEN_LONG_WIDTH_PLAN.md) tested all 12 policies
on independent widths64/128/256 at 2w and 4w ticks. No tuning, additional
training or checkpoint selection. The optimized recurrent unroll was
verified bit-for-bit equal to the original on a small bank. Every generated
label is checked by both direct Python integer sum and ripple arithmetic,
including sums beyond fixed-width integer limits. Every sampled/greedy
word was independently verified. Each width has 64 uniform, 64 balanced
carry-run stress, and 32 all-propagate draws shared across all policies.

Mean exact uniform whole-word success percentage at 4w ticks:

| Width | Ordinary | Hidden .1 | Hidden .3 | Logit |
|---|---:|---:|---:|---:|
| 64 | ~0 | ~0 | 99.7575 | 70.3125 |
| 128 | ~0 | ~0 | 99.5234 | 50.5208 |
| 256 | 0 | 0 | 99.0448 | 29.6875 |

At all three widths the .3 arm gives 192/192 greedy correct (all three
continuation streams on the same 64 independently generated test words); sampled
counts 192/192, 191/192, 192/192, respectively. The uniform width256
mean bit accuracy 99.9963% and carry accuracy 100%.
Width256 balanced stress exact mean 98.3718%, greedy190/192, sampled187/192;
logit31.25% (60/192 greedy), fixed1.56% (3/192). All-propagate width256
remains relatively good for ordinary (88.42% exact) and .3 noise
(93.58%), supporting the mixed-input composition interpretation.

The .3 noise-trained policies compute correct full 257-bit outputs
for 256-bit operands, despite training only width1–5 with six recurrent
ticks and terminal whole-word reward. Inference here uses up to 1024
ticks, matched across arms; this is evidence of algorithmic inference-
depth/width generalization, not improved native-budget competence or a
proof of unlimited precision addition. Every continuation comes from
one selected base seed (other three ordinary qualification seeds failed),
so do not infer success frequency across independent initializations.

Artifacts: independent_replay.py/.json; frozen_long_width.py/.json.
No new training conducted in the independent audit or frozen follow-up.
