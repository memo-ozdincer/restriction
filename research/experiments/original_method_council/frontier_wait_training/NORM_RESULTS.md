# Norm-only control largely explains the wait-training gain

Preregistered [NORM_PLAN.md](NORM_PLAN.md) in response to root scalar discovery. [norm_probe.py](norm_probe.py), [norm_probe.json](norm_probe.json), [complete per-case query norms, relative updates, rescaled predictions](norm_probe_raw.json.gz). All 12 frozen models, three original banks. Exact original per-hop NumPy predictions and independent map oracle checked before intervention. No training, no labels used to transform states, no changed recurrence or static memory; only positive scalar at release. For each model use its own pre-delay norm or transplant the other model's per-example growth ratio (other model release norm / other model pre-delay norm) times recipient's pre-delay norm. Thus direction remains exactly its own. Shared decoded endpoint scope identical to initial report. **No scaled intervention changes the release argmax in any scoped case.** This is a mechanistic diagnostic, not recommended deployment or novelty claim.

## 1. Direct causal test

Eight-key cut1, wait8, all-four correctly decoded release N529:

| Policy | Mean release/pre-delay query norm | Relative first release update | Actual suffix all correct | Own pre-delay norm matched | Wait arm growth ratio matched | Ordinary growth ratio matched |
|---|---:|---:|---:|---:|---:|---:|
|Initial|3.14|.436|2|509|56|14|
|Ordinary|3.21|.437|9|469|71|9|
|Irrelevant|3.17|.421|9|456|56|11|
|Wait-trained|2.53|.543|43|445|43|25|

When all four not just decode same endpoint but have *exact entire prefix and delay trace*, matched N511: actual suffix2/8/9/41; pre-delay norm494/452/442/430; wait growth ratio53/67/54/41. So the prior counterexample (correct prefixes, stuck latent state) is largely explained by scalar geometry. Resetting residual magnitude also makes baseline outperform trained wait model. Ratio-only controls reproduce or exceed targeted gains without altering learned representations or weights. The strong wait gain does not uniquely imply new representational compatibility or a superior algorithm. It is fully consistent with training reducing query norm growth and the correspondingly stronger relative release update.

|Bank|Common scope|Actual (initial/ordinary/irrelevant/wait)|Own pre-norm (same order)|Wait ratio (same order)|
|--|--:|--|--|--|
|8keys cut3 wait8|484|33/66/47/197|472/463/461/475|122/147/114/197|
|16keys cut1 wait8|449|3/4/2/27|413/359/370/365|30/29/17/27|

Other-bank wait growth lower too: 8 cut3 2.61 vs3.17/3.17/3.21;16 cut1 2.68 vs3.11/3.25/3.12. On 8 cut3, transplanting wait growth ratio into controls only partially closes gap, but stronger simple pre-norm scaling closes it nearly entirely. No claim whole residual difference mathematically decomposed; norm is at least a decisive causal variable on these banked examples.

## 2. Re-read the exact spectacular earlier case

Seed43 test10 cut1 wait8: all four have correct nine copies of3 before release. True suffix12,2,7. Recorded query norms and actual continuations:

|Policy|Pre-delay norm|Release norm|First release relative update|Actual suffix|Own pre-norm suffix|Wait growth ratio suffix|
|--|--:|--:|--:|--|--|--|
|Initial|9.13|26.56|.48|12,12,3|12,2,7|12,2,7|
|Ordinary|9.79|22.77|.43|12,3,3|12,2,7|12,2,7|
|Irrelevant|9.37|30.01|.48|12,12,12|12,2,7|12,2,7|
|Wait|9.92|16.87|.92|12,2,7|12,2,7|12,2,7|

Actual norms during 8 wait ticks (not initial invocation):
- initial11.08,13.10,15.36,17.67,19.96,22.20,24.40,26.56
- ordinary12.15,13.00,13.84,15.18,16.92,18.81,20.77,22.77
- irrelevant11.29,13.58,16.13,18.80,21.55,24.35,27.17,30.01
- wait12.62,12.96,13.58,14.25,14.92,15.59,16.23,16.87

Giving wait-trained actual query the ordinary model relative growth (2.326) enlarges it to23.06 and degrades prediction to12,7,7. Merely rescaling all older states recovers full native suffix, without handover, alignment or altered recurrence. This is decisive raw evidence for ordinary scalar residual inertia on the previously strongest wait-only exemplar.

**Decision:** the initial training pilot established targeted liveness transfer; this adversarial experiment removes grounds for interpreting it as a new computational method. Greater relative update strength through moderated accumulated residual magnitude explains much of the measured gain; a stronger norm reset already outperforms all learned models. Coupled with lost static long capability and failure at wait16, no reason to train larger or market novelty. Preserve the phenomenon and negative evidence. Local NumPy only, no new jobs.
