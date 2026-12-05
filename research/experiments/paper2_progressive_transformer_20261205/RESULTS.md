# Learned continuous attention: competence recovered, exact arbitrary-length homogeneous native execution

**Decision:** three models qualify on every finite test length5..128; an exact-real native arbitrary-length theorem closes on one actual learned checkpoint for **all-zero inputs with only the first reset flag set**. Other binary words or resets are not formally certified. An earlier failed progressive model has an exact native wrong-prefix invariant for every extension. CEGAR single-region fine-tuning fails. Preserve all results, not only qualified arms.

## Eight controlled training arms

Local causal two-key continuous softmax attention, post-residual LayerNorm, ReLU FFN, second post-residual LayerNorm; shared block, native input recall. Same architecture as earlier fixed-length proof. Widths2–8, terminal BCE, horizon L..3L+4 uniform, H8 (633 parameters), H16 (2289), one seed42 per width. Ordinary full backprop versus progressive randomized detached native prefix; same training input/horizon stream within each pair. Work proxy forward token-steps+2×backward token-steps, cap92,160,000. Ordinary7035 updates, progressive10204, realized92,158,272 and92,154,688 respectively; ~80–85s H100 training per arm. Not binary reward RL. AdamW .003 and exact binary32 weights serialized as JSON; TF32 off.

Original pure parity input uses first-only flag. After first H8 progressive failed, independently registered reset-parity variant with same architecture and native input tags (bit,reset), first flag mandatory, reset rate0/.25/.5 per batch. Target XOR since most recent reset including its bit. Qualification requires all finite samples at 2L+8 and4L+8 for every L5..128, both pure and mixed reset banks. Pure exhaustive <=8; mixed exhaustive <=5, otherwise128 random words per length.

| Task | H | Method | L5 pure @4L+8 | L128 pure | L128 mixed | All gate sample-horizon counts | Gate |
|---|---:|---|---:|---:|---:|---:|---|
| Pure |8|ordinary|21/32|0/128|—|1242/31680|FAIL|
| Pure |8|progressive|21/32|0/128|—|1332/31680|FAIL|
| Pure |16|ordinary|32/32|128/128|—|31680/31680|PASS|
| Pure |16|progressive|5/32|0/128|—|44/31680|FAIL|
| Reset |8|ordinary|20/32|0/128|3/128|8298/64192|FAIL|
| Reset |8|progressive|32/32|128/128|128/128|64192/64192|PASS|
| Reset |16|ordinary|32/32|0/128|128/128|35782/64192|FAIL|
| Reset |16|progressive|32/32|128/128|128/128|64192/64192|PASS|

H8 reset/progressive combination recovers broader competence absent in either pure progressive or reset ordinary; H16 pure ordinary qualifies, so progressive is not necessary. Reset-ordinary H16 solves mixed L128 but not pure L128; mixed panels alone conceal long unreset propagation failure. H8 reset-progressive min pure L128 margin8.95, mixed8.34; pure states almost stationary (FP32 residual~1e−6), mixed reset states may oscillate (~1.7256 residual) despite correct outputs.

## Exact reachable wrong-prefix theorem on failed H8 pure progressive

The numerical wrong states continue wrong at 16L+32: width5 21/32, width8 114/256, width16 17/128, width32 1/128, width64 0/128. Median wrong-site residual approaches2e−16–4e−16 in float64, not merely slow propagation. Suffix+prefix parity clustering retains wrong margins.

For native pure prefix011, numerical center synthesis followed by exact Arb 160/256-bit derivative-product proof and4096-bit native entry: by tick12, exact real recurrence enters inner r=2.5e−5 about certified center, outer R=1e−4. Two-step return norm<.438, return deviation<1.095e−5, third bit strictly *wrong* (true parity0, positive logit margin>1.363). Every subsequent tick, including arbitrary independent coordinatewise additive disturbances<=1e−10 **after entry**, remains wrong at third output. By left-only causality, any finite right extension has the same persistent native failure from tick12. This is an exact negative theorem for the failed learned checkpoint, not proof that other models cannot learn. Serialized replay rechecks hash and all inequalities, rejects K=1 corruption.

## Exact native arbitrary-length theorem on qualified H8 reset-progressive

**Theorem:** For every L≥1, all bits zero, first reset flag1 and every subsequent flag0, exact-real native execution with original learned 633-parameter weights and zero disturbances outputs strictly correct negative logits at every position forever for **t≥max(104,L+40)**. The time bound is conservative. This is genuinely native arbitrary-width computation, but only this homogeneous family. No arbitrary mixed-input or IEEE32 execution claim.

Also, in the same model the unreset translation-invariant bulk exact-native trajectory enters a wrong positive-logit region by tick63 and remains there indefinitely in absence of boundary influence. Every actual site j>t≥63 in a sufficiently long all-zero word follows this wrong state by its finite causal cone. Hence no width-independent constant tick strict correctness guarantee: the proven computation truly must receive a boundary correction, rather than classifying zeros locally.

Proof, directed Arb intervals, actual dyadic weights and constants:
1. For j>t the native hidden values are equal to the unflagged bulk recurrence G(u)=F(u,u) by local causal dependency, no perturbations. Exact4096-bit native entry by63 into r=2.5e−11, R=1e−10; 4-step product norm<.385, strict wrong margin>9.29093.
2. Spatially tiled correct-state template: first J=64 dyadic centers then repeated bulk center. Exact interval AD gives local block bidiagonal Jacobians A_j,B_j over radius R=1e−5. For K-step varying derivative products the row block at offset d obeys interval recurrence C^k[j,d]=A_j C^(k−1)[j,d]+B_j C^(k−1)[j−1,d−1]. Support k and repeated bulk suffice to check finite J+K+1 rows for all widths. All partial norm+residual bounds stay within outer R, K=8 return <=1.251234e−6<r=2.5e−6, product norm<.500494 and correct margin>9.43104. This does not freeze nominal Jacobian.
3. For j≥J define p=t−j, zero-indexed. At p0 previous self is pre-wave; at each p previous pred has same p. Exact finite boxes B_p p=0..39, verify F(B_{p−1},B_p)⊂B_p (p0 uses W outer) using componentwise exact interval-AD mean value bound. At j=J−1 verify actual finite 4096-bit native boundary trace lies in B_p at corresponding tick. For p≥32 each B_p inside solved r with strict correct readout.
4. Check first J boundary sites in r for K consecutive native ticks96..103. Causal independence and K-step return imply all boundary sites remain in r each subsequent tick. For j≥J and p≥40, K-step causal cone at t−K all inside r by ordinary-time induction (p≥32 there; earlier boundary sites already settled). The return applies to that cone no matter the right suffix. Thus all native positions correct at stated uniform horizon; shorter widths inherit the exact prefix trace.

First proposal R=1e−6,p40 fails exact phase inner inclusion despite all preceding phase inclusions. Diagnosed refinement R=1e−5,p32 passes, unchanged weights. Fixed serialized checker at256/4096-bit independently rechecks inequalities, rejects corrupted phase0 zero-radius control. Files wave-proof.json, wave-proof-replay.json and code.

### Broader family attempts

Actual numerical allones wave correction latency beyond position grows to105 at512, unlike allzero p+1; alternating has nonstationary prewave. Registered arbitrary zero tails after 01,10,11: solved-state conditional persistence passes all3, but native slanted phase proof cannot close (interval wrapping / LN variance enclosure). These are abstraction failures, not model failures. Keep all negatives. No unrestricted proof.

## CEGAR exact wrong region

Original H8 pure progressive fork, train only verified prefix011. Native starts T12–24; wrong-region starts uniformly sampled inner radius T1–6; center-only control T1–6. Matched ~1.2M recurrent work each, AdamW LR1e−4 then original .003 registered after observed low-amplitude failure. At LR1e−4 all three unchanged word-level counts (L3 7/8, L8 114/256); none fixes native011. At LR.003 still none fixes native011, L8 native32/256 and box/center15/256. No corrected proof attempted. This targets actual certified wrong native region, not globally competent uncertified model. No general CEGAR impossibility claim.

## Accounting and replay

H100 jobs1492230,1492269, def-zhijing, both complete, allocations6m47s +7m27s=14m14s. uv pinned /scratch/memoozd/persona/.venv/bin/python, torch2.8.0+cu128 numpy2.4.6, H10080GB. All per-arm weights and raw selected gzip trajectories retrieved. scratch /scratch/memoozd/rrl/paper2-progressive-transformer-20261205, source and output manifests stored. Local Apple M1, python-flint0.9 Arb check via /tmp/paper2-proof-venv, CPU torch2.15.0 for repair. No historical model or manuscript modified. Initial diagnostic hit numpy int64 serialization at end; log retained, cast-only fix reran. Stress extension GPU job1492313 submitted with same frozen weights and fixed float64 stress banks; partial local stress was discontinued in favor of complete GPU replay, preserved results and log. No new training.

Run train.py / train_reset.py (scheduler scripts), diagnose.py model.json, wrong_prefix.py progressive-h8-s42.json, wrong_prefix_replay.py progressive-h8-s42.json wrong-prefix.json, wave_proof.py reset-progressive-h8-s42.json, wave_replay.py reset-progressive-h8-s42.json wave-proof.json, tail_proof.py reset-progressive-h8-s42.json 01 (also10,11), cegar.py / cegar_lr003.py. Certificates use exact real map with Arb trusted arithmetic, not Lean/Coq or unconditional libm verification. Serialized artifacts and inputs are compact.

## Structured long-width stress, completed

Frozen float64 GPU replay job1492313 (55s H100, all output hashes match), same 16-word panels at lengths256,512,1024,2048 and both 2L+8 /4L+8: 8 structured (constant, alternating, period3, isolated leading/trailing one) and8 random; reset models additionally sparse-reset panel. No training.

| Model | Pure across all horizons | Mixed across all horizons | L2048 pure/mixed at8200 |
|---|---:|---:|---:|
| Plain ordinary H16 |128/128|—|16/16 pure|
| Reset progressive H8 |128/128|128/128|16/16 each|
| Reset progressive H16 |120/128|120/128|15/16 each|

The apparently perfect H16 reset-progressive gate concealed a **specific leading-one-followed-by-zeros failure**: index6 of structured bank wrong first at zero-index23, every length and both horizons, pure and sparse-reset. H8 reset-progressive and plain ordinary H16 solve every extra finite stress case. That empirical counterexample explicitly falsifies universal competence for H16 reset-progressive notwithstanding perfect random L≤128 panels. No universal theorem inferred for either surviving stress arm. Local NumPy independent replay of ordinary H16 confirms exact16/16 width256 and512 both horizons and first width1024 horizon; discontinued solely to migrate expensive quadratic work to GPU. Logs preserve actual partial output.

Total H100 allocation 15m09s (training14m14s + stress55s), all three jobs completed with exit0. No live jobs from this task.
