# Soft weight sharing: partial protection, not hard-tie superiority

All 24 originally registered endpoints completed locally after Trillium SSH
authentication expired (no remote job submitted). Shared isolated Torch 2.15.0
CPU environment, two single-thread processes maximum. The 4-endpoint seed42
pilot ran first; its observed protection against untying motivated the
registered `FOLLOWUP_PLAN.md` to distinguish restoration versus superiority and
terminal-RL behavior. No configurations or hyperparameters altered. The six
qualified checkpoint/objective combinations share all exact original seeds,
weights/Adam state (copied for untied blocks), task/action/noise random streams,
600 updates and query/attention ticks. All forks derive from terminal CE-trained
competence; RL below is terminal reward **continuation**, not pure RL acquisition.

## Primary results

Mean exact greedy correctness percentages, three seeds (256 examples/bank;
counterfactual both uses 445 altered-answer pairs). All native 1–4 banks remain
above qualification (minimum 242/256 across all arms), so deep losses are not
simply native acquisition failure. Frozen prefix (same published project
checkpoint, no additional training): native 99.87%, 11-hop74.74%,15-hop30.86%,
15 all-step27.34%, counterfactual64.64%. All 7/11/15-hop inputs here are 16-key
single-cycle graphs, so no wrap at those hops. Same known target per iteration
is exact progress, indexed by f^t(start); not a fixed answer scored repeatedly.

| CE continuation | native4 | 7-hop | 11-hop | 15-hop | all15 | 31-hop* | CF both |
|---|---:|---:|---:|---:|---:|---:|---:|
| hard | 98.70 | 88.54 | 64.19 |16.67|13.54|7.03|52.28|
| free |99.09|83.33|64.19|30.73|27.86|5.47|54.08|
| soft .1 |99.74|97.92|72.66|31.51|28.39|6.12|61.95|
| soft 10 |100.00|99.87|82.81|34.11|32.03|5.60|74.53|

| Terminal-RL continuation | native4 | 7-hop | 11-hop | 15-hop | all15 | 31-hop* | CF both |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| hard |98.83|86.85|71.48|40.49|35.29|3.78|50.19|
| free |97.27|68.36|34.90|16.15|8.85|5.34|17.68|
| soft .1 |95.18|58.20|25.78|11.33|3.65|5.34|10.86|
| soft 10 |99.09|97.14|66.93|20.96|17.19|6.12|51.69|

*31-hop bank wraps to previously traversed states; not distinct longer paths.
All fail reliable 31-hop computation. Chance on 16 IDs is 6.25%.

Soft10 CE improves materially over matched hard or free in 11-hop/CF,
modestly over frozen in 15-hop (+3.25 points), preserving native 100%.
Effect aggregation masks heterogeneity; seed44 is primarily protected from
ordinary re-training degradation, not improved relative to frozen. Soft10 RL
protects vs free on 7/11-hop and CF, but falls well below hard-tied RL on
15-hop and below frozen. This is not a universal soft-tying advantage. Soft.1
can be worse than no penalty in RL. The objective matters.

Per-seed counts of exact 15-hop final / each of 15 steps, out of 256:

| objective | seed | frozen | hard | free | soft .1 | soft 10 |
|---|---:|---:|---:|---:|---:|---:|
| CE |42|28/19|42/39|12/3|36/27|55/50|
| CE |43|29/16|72/64|60/50|42/30|40/34|
| CE |44|180/175|14/1|164/161|164/161|167/162|
| RL |42|28/19|122/104|26/8|29/10|16/8|
| RL |43|29/16|98/90|51/27|31/11|34/21|
| RL |44|180/175|91/77|47/33|27/7|111/103|

Exact cosine means after training:

| Objective | hard | free | soft .1 | soft 10 |
|---|---:|---:|---:|---:|
| CE |1|.9934405|.9985337|.9999873|
| RL |1|.9878078|.9871105|.9997110|

Strong cosine does not make training equivalent to a hard tie: each copied
block receives independent gradients and Adam moments. Only 6 corresponding
weight matrices regularized; norm/bias/readout remain free. The hard architecture
has 10,224 parameters versus 35,856 for all other modes. A favorable soft outcome
thus compares more parameters at matched effective depth, not higher parameter
efficiency than hard tie. Soft vs free controls for parameters.

## Frozen phase-interchange discriminator

No training modification; phase schedule diagnostic on the same 15-hop bank,
with each mode's usual periodic phase0 first, then average of other rotations
(phase1–3), then average of each individual block used 15 times. This is not
oracle-selected block performance, is not a new trained solution, and does not
change the true task/hops.

| objective/mode | ordinary periodic final | rotate starts1–3 mean | single-block mean |
|---|---:|---:|---:|
| CE hard |16.67|16.67|16.67|
| CE free |30.73|32.20|34.64|
| CE soft.1 |31.51|31.29|30.79|
| CE soft10 |34.11|33.38|33.95|
| RL hard |40.49|40.49|40.49|
| RL free |16.15|11.98|18.62|
| RL soft.1 |11.33|10.29|21.61|
| RL soft10 |20.96|23.87|24.09|

Strong penalty restores near interchangeability, but free blocks are sometimes
more reusable individually than periodically. **One particularly clear example:
seed44 soft.1 RL goes from 27/256 final at ordinary periodic scheduling to
172/256 when block3 alone repeats.** All four single-block values 13,62,120,172;
no claim that arbitrary block selection would recover this result unassisted.
This is descriptive, not a prespecified superiority metric. It suggests a
trained deeper model can possess a useful isolated computational transformation
that deploying its full sequence of blocks does not exploit. The final block
trained only for 4-hop native cases, not supplied 15-hop examples. However,
mean single-block diagnostic does not beat hard RL; not enough to justify
architecture-wide mechanistic claim. It is also an inference schedule change,
not evidence that a model discovers a better schedule itself.

## Verification, accounting, provenance

Local unit test: original tied forward vs repeated cloned layers bit-identical at
fork for 1,4,8 hops; all parameters and Adam tensors exactly cloned with distinct
storage; first 10 original hard CE updates and our no-penalty hard path match
entire model+optimizer digests/counters bitwise. Penalty nonzero gradient tested
after deliberate weight difference. Independent NumPy replay (no torch) of
216 primary panels, all primary exact counts match; one intermediate count at
18th tick in a single 31-hop wrapping panel (seed44 free RL, difference one).
Max expected probability discrepancy 5.38e-5, retained verbatim in audit.json.
All bank SHA, source checkpoint/Adam hashes and paired RNG streams match.
All weights and records archived (archive.sha256); input copies remain local,
identical hashes to already archived `ut_frontier_pilot/results.tar.gz`.

Each endpoint 115,200 sampled terminal actions, 600 updates; query ticks
287,808/290,112/282,816 for seeds42–44 respectively. Attention pair ticks
2,590,272/2,611,008/2,545,344. These count recurrent forward exposures;
backward unroll through same ticks. Soft penalty adds 10,800 tensor-pair cosine
computations and 14,745,600 paired matrix elements per endpoint, with extra
backprop and Adam across more parameters. Do not equate exact recurrent tick
matching with total FLOP matching. Under CE proposal rewards are diagnostics,
not policy gradient. Mixed-group counts (sum 3 seeds) CE hard/free/soft.1/soft10
194/373/168/129; RL 1164/669/781/233. Under RL strong soft penalty suppresses
mixed reward opportunities while improving native correctness, a plausible
contributor to slower productive improvement, not a proven causal mediation.

Local cross-host drift is substantial on some hard continuations relative to
old Trillium Torch2.14.1 outcomes (e.g. hard RL seed42 old15/256 vs local122/256).
That is why we use newly run exact same-platform controls, not historical
continuations as causal comparators. Frozen weights are identical and evaluated
prior metrics are fixed. Local backend difference not isolated. Result archive
includes all 24 endpoint weights, complete records/logs, source/input hashes,
independent audit, preregistered decisions. No remote jobs, no new large data.
