# Frozen 2048-bit fixed-budget boundary — negative

Job3000557, def-zhijing/compute, tri1203, one 192-core node,
COMPLETED43s exit0. All three frozen models evaluated exactly500 loops
on the same eight independently generated 2048-bit input words.
No new training or checkpoint selection.

| Model | Exact output words (0–500 loops) | Wrong bits at500 | Bit accuracy at500 |
|---|---:|---:|---:|
| Published | 0/8 | 2859/16384 | 82.55% |
| Clean continuation | 0/8 | 2334/16384 | 85.75% |
| Noise continuation | 0/8 | 2365/16384 | 85.57% |

No model produced even one fully correct word at any loop in the window.
Noise's speed advantage on 512/1024 does not translate into exactness
at this doubled width and fixed500-loop budget; residual bits are
approximately the same as ordinary continuation. This does not test
eventual exactness beyond500 or establish that it cannot be achieved.

Per-case wrong-bit counts at500 (same case order):

| Case | Published | Clean | Noise |
|---:|---:|---:|---:|
|1|298|135|362|
|2|420|359|208|
|3|197|217|333|
|4|483|443|456|
|5|239|294|248|
|6|291|468|210|
|7|365|224|269|
|8|566|194|279|

All stored 1024/2048 generated bank bits and targets are archived in
`../source/generated_banks.json`; independent XOR recomputation and
byte digests verified all six bank/weight identities, exact metric curves
and persistent ticks. No retraining or additional long inference for
this audit. [Audit script](audit_generated.py), [output](audit.txt),
[manifest](results.sha256), [scheduler evidence](scheduler_evidence.txt).
Remote source/metrics and original immutable weights via symlink at
`/scratch/memoozd/rrl/ut-published-progressive-large-20261202/`.

Stop at this discriminating boundary rather than extend horizon/seed
count to chase a better result. Our main finding remains a meaningful
speed benefit in a *published already successful* algorithmic learner,
but not demonstrated superiority in asymptotic ability.
