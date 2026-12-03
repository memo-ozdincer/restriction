# Actual looped model computes but does not expose a reusable native state
No GPU/CPU cluster jobs; SSH authentication denied per parent. Used actual
locally cached published Kohli checkpoint (28,519,680 parameters), original
4-layer repeated GPT2 implementation and exact vocabulary/context, local
isolated PyTorch2.8.0 + Transformers4.53.3 FP32 Apple MPS. Offline
dependency install failed due uncached regex; isolated online install
succeeded. Checkpoint and full source data SHA256 match prior pinned
artifact manifest, no weights changed. Local frozen script52.77s, early
followup85.93s; initial smoke failed last-token-vs-full-projection exact
equality due matmul shape, corrected hook then exact parity each forward.
Official compatibility gate49/50 native12 at8 loops.

## Same final goal, two different histories producing identical state
48 families (24 each4+4,8+8), each two different valid prefixes converge
to same intermediate entity and two otherwise-matched suffix sequences
yield different exact final answers. 192 queries, none exactly present
anywhere in full released training artifact. Atomic map complete2000
entries, every relation a 200-entity permutation. Exact verifier used
only to create diagnostic pairs and score final outputs; true midpoint
used solely in explicitly labeled oracle diagnostic.

All96 histories read out the correct prefix entity at loop8. Each
actual continuation has8 prefix +8 suffix recurrent calls (shared prefix
computed once for two queries, same amortization all carry arms); direct
full prompt has16. Native terminal answer, no training, no intermediate
labels. Both changed suffix answers and both histories needed for complete
family metric.

| Interface | 4+4 exact /96 (families /24) | 8+8 exact /96 (families /24) |
|---|---:|---:|
|Native full prompt16|95 (23)|82 (14)|
|Own hard decoded token|96 (24)|96 (24)|
|Own soft-token expected embedding|96 (24)|96 (24)|
|Norm-matched soft token|96 (24)|96 (24)|
|Raw final hidden carry|82 (18)|5 (1)|
|Raw carry norm-matched to mean token embedding|2 (0)|0 (0)|
|LayerNorm final hidden, norm-matched|1 (0)|0 (0)|
|True midpoint token (oracle diagnostic)|96 (24)|96 (24)|

Strong ordinary explicit token and soft-token baselines dominate every
claimed raw transfer improvement. This is an externally provided
segmentation diagnostic, not learned self-orchestration, and
classical relation-array interpreter is exact and vastly cheaper.

### Raw same-state witness
Family5, token IDs (entity index = ID-1), both four-step prefixes lead
to entityID195. Histories start124 and179, operations
[201,202,208,207] and [210,210,205,201]. Suffixes
[208,203,209,207] vs [208,203,204,207] require final IDs14 and152.
Both independent prefix readouts correct195, and all native full,
hard, soft and norm-soft continuations return [14,152] on both histories.
But raw hidden carry returns [14,152] from first history and [105,111]
from second. Raw prefix vector norms901.94 vs614.69, mean entity input
embedding norm9.42. At8+8 family34 both prefix readouts ID8 yet raw
returns [3,3] vs [158,43] (targets [102,43]); all ordinary
controls return both targets. Three4+4 families and one8+8 exhibit
history-dependent raw success mismatch. No universal same-state
equivalence or formal hidden-code claim; geometry and norm remain
confounds. Fixed token-norm compression destroys raw operation.

## Pre-readout follow-up: does latent computation survive before own answer?
Hypothesis registered after observing frozen interface success for4+4
and failure for8+8, but hard/soft saturation and no wrong-prefix events.
All48 families, fixed early prefix depths, remainder of16 loops devoted
to suffix. No selected per-row exit. Early depth-specific outcomes:

| Prefix length/ticks | Incorrect prefix histories /48 | Hard exact /96 | Soft exact | Norm-soft exact | Raw exact | Norm-raw exact |
|---|---:|---:|---:|---:|---:|---:|
|4 /1|48|0|4|4|4|2|
|4 /2|6|84|84|84|44|0|
|8 /3|48|0|0|0|0|0|
|8 /4|9|78|62|74|0|0|

Zero unique unscaled-raw correct single outcomes from wrong prefix missed
by both hard/soft controls; zero unique raw complete changed-suffix pairs.
Lower-compute8-suffix diagnostic likewise zero raw paired recoveries.
One **norm-scaled raw** selected event survives: family5 second history
at prefix loop1 reads ID4 instead of true195 (correct probability
.0028153). At suffix loop15 norm-scaled raw returns both exact changed
answers [14,152], while unscaled raw and soft outputs [18,18] and hard
[83,125]. This is a single paired exception, below preregistered >=3
distinct family gate; not sufficient to establish usable semantic carry.
Same family later at loop8 is the incompatible-history example above.
Second, a known normalized-soft-token method recovers family33 first
history (prefix loop4 predicts73 vs182, correct probability.16499):
normalized soft gives [69,70] correct; hard [169,1], raw [3,3],
unmodified soft [200,173]. This is not our proposed latent method.

**CULL training/streaming-improvement claim.** The model's own decoded
answer is a perfect interface on these panels; raw state not reliably
reusable even after correct answer readout, and pre-readout exceptions
are too rare to support a method. This does not prove an impossibility
for learned latent memory. Need new *qualifying* native challenge before
adapter training; do not follow with architecture shopping. The
program-as-function and mixed-value join proposals in PLAN.md remain
unlaunched; prior Ouro sealed workspace served as independent red-team
negative. Prior art [Coconut](https://arxiv.org/abs/2412.06769) continuous
autoregressive state and [Huginn](https://arxiv.org/abs/2502.05171)
continuous compute overlap generic carry; [Kohli](https://arxiv.org/abs/2604.07822)
already explores latent compositional extrapolation; no novelty claim.

All raw scores at each loop raw.json and early.json, prefix native raw
vectors prefix_vectors.npz, per-family witness summary via analyze.py,
source/artifact hashes and environment. No new training/Slurm jobs;
large public checkpoint remains in existing local cache. No user data
or private model needed.
