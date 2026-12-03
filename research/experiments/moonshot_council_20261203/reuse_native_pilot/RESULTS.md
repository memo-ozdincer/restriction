# Native continuous operand interface: delays failure, does not solve extrapolation
Hypothesis derived from exact prior self-render rescue: can a recurrent model learn a reusable write interface without a discrete semantic refresh or classical assignment at inference? Three distinct hypotheses, prior-art cull and selected design registered in [PLAN.md](PLAN.md). Closest primary prior [DiscoLoop](https://arxiv.org/abs/2607.00341) already finds decoded-but-misaligned bridge entities and training-free realignment. No novelty claim for this architecture or diagnosis.

One learned continuous 10-coordinate payload per record, raw immutable key maintained. Every recurrent block writes arbitrary continuous values (not target bits); same input stem (TIED) vs distinct recurrent stem initialized identically (UNTIED). Shared attention/FF and original final argmax readout. No intermediate labels, no input or write quantization in primary training/inference, no assignment, no oracle. Same task, seed data, fixed loop count log2 p, 6000 ×48 maps and original optimizer; **terminal-label CE**, not RL. All four registered local arms completed ~37–38s each in parallel. Tied44,746 params, untied46,090, old baseline44,096. For seed43 each arm5,165,952 learned block-node calls,68,828,160 attention-pair ticks,8,610,048 encoder-node calls,5,165,952 extra write-node calls,45,794,304 final decoder pair ticks. The original same-seed model uses same block/attention but one input encoder per example and no write, so this is not exact FLOP match. Same payload arms have identical forward work, different unique parameter counts. No GPU jobs; SSH unavailable per parent at start.

## 1. Native qualification and same-bank extrapolation
|Arm|n16 p1 cycle/random /128 each|p2|p4|p8|changed-answer both /128|native qualified|
|---|---:|---:|---:|---:|---:|---|
|tied42|114/116|0/0|0/0|0/0|0|no|
|untied42|128/128|0/0|0/0|0/1|0|no|
|tied43|128/128|128/127|126/125|125/126|123|yes|
|untied43|128/128|121/120|119/120|118/121|121|yes|

Both seed42 payload arms fail acquisition despite original static42 baseline qualified. Thus write interface can itself obstruct acquisition; don't assume benefits are general. Both seed43 arms qualify. Exact single-cycle banks, whole-map counts /128 at prescribed native logarithmic loop budgets:
|Model|n32 p16|n64 p16|n64 p32|n128 p64|n256 p128|
|---|---:|---:|---:|---:|---:|
|old static42|0|0|0|0|0|
|old static43|21|0|0|0|0|
|old dynamic42|1|0|0|0|0|
|tied43|113|56|21|0|0|
|untied43|109|47|29|0|0|

Old endpoints were freshly replayed on IDENTICAL new exact banks (not previously selected archive). Qualifying new random/changed-pair both scores n64p16 tied60/41, untied37/37; n64p32 tied20/14, untied17/16. All n128 and256 whole scores zero. So the payload bottleneck likely helps somewhat, but tied input closure itself not convincingly superior to untied; no ambitious gate and no native n1024 run.

## 2. Raw stage diagnostics: early errors are almost all decoding collisions, later failures intrinsic
Registered frozen [AUDIT_PLAN.md](AUDIT_PLAN.md). Every actual final model hash, initial base tensors, exact full training stream SHA and all native/heldout predictions replayed exactly. Independent cycle decomposition verifies every target; confirmed 901,120 final output labels (20,480 each for failed42,430,080 each qualified43) and exact stored stage traces. Old native baseline fresh arrays and all new stage/diagnostics in audit.json and audit_raw.npz.

On tied43 native n64 p16, same model trace, we can posthoc correct output-only collisions by freezing rows whose greedy-selected column is unique and resolving remaining rows/columns via deterministic max margin. This is existing classical decoder diagnostic, **never fed into recurrence**.

|Stage power|Greedy complete /128|Collision-only complete /128|Wrong nodes|Wrong unique rows (cannot repair by freeze rule)|Payload RMS|Payload sign match to own current decoded bits|
|---|---:|---:|---:|---:|---:|---:|
|1|128|128|0|0|1.00|100%|
|2|127|128|1|0|2.66|99.81%|
|4|86|128|44|0|2.91|98.89%|
|8|71|128|76|0|2.92|97.95%|
|16|56|126|116|1|2.92|96.76%|

Untied43 same bank correction 128/128/128/128/127 across powers1..16 despite greedy128/61/52/48/47. This suggests latent operator retains considerable globally consistent information beyond independent row argmax. Importantly no improvement claimed for unassisted inference; corrected *readout* not used by model.

At n256 p128 tied43, native stage complete128/81/2/0/0/0/0/0; posthoc collision correction128/128/127/119/40/0/0/0. Wrong unique rows per power2..128 = 0,1,3,49,636,2905,5441. Early nearly-perfect latent decoded global permutation, later intrinsically wrong even on rows that collide with nothing. Untied43 analogous posthoc128/127/116/103/44/0/0/0. This is distinct from direct old native interface catastrophic failure and separates early output coupling from later recurrence.

Actual continuous payload from terminal-only learning aligns with own decoded successor raw signs exceedingly well despite no coordinate labels. Tied43 n64 p2 cosine.953, sign99.81%, p16 cosine.878, sign96.76%; RMS2.66→2.92. Untied p2 cosine.881/sign96.25% vs p16 .833/93.05%, RMS3.92. These comparisons are with **own decoded bits**, not true labels, so not proof of semantic equivalence. The learned payload and original raw input interface dimensions permit this alignment but never instruct specific coordinate semantics. At n256 tied p128 cosine drops .778, sign90%, payload RMS2.27. Raw first8 payload vectors saved.
On the 71 tied43 n64 p16 cases where own p8 whole readout is exactly correct, native next51/71 vs own previous map re-encoded raw bits71/71. Untied43 36/48 vs42/48. Thus same-dimensional structural closure delays failure but outputs still not reusable as fresh inputs. This reproduces earlier raw interface phenomenon, rather than solving it.

## 3. Final causal control — normalize magnitude or preserve signs?
[CANONICAL_PLAN.md](CANONICAL_PLAN.md) registered after observed payload sign/magnitude. Same frozen model, transform every self-produced payload before its encoder: per-vector RMS1 (direction preserved) or each coordinate sign-only ±1. No target bits, output decode, assignment or learned parameter changes. Causal diagnostic not novelty (quantization and normalization established). Every qualified arm and variant on same archived cycle/random/changed pair banks.
|Model/mode|n64 p16 cycle/random/CF both|n64 p32 cycle/random/CF both|n128 p64 cycle/random/CF both|n256 p128|
|---|---:|---:|---:|---:|
|tied native|56/60/41|21/20/14|0/0/0|0/0/0|
|tied RMS1|31/36/25|11/7/2|0/0/0|0/0/0|
|tied sign|49/54/40|36/38/47|2/3/1|0/0/0|
|untied native|47/37/37|29/17/16|0/0/0|0/0/0|
|untied RMS1|0/0/0|0/0/0|0/0/0|0/0/0|
|untied sign|0/0/0|0/0/0|0/0/0|0/0/0|

Sign-only partly improves later-depth tied endpoint, severely hurts untied and does not meet ambitious criterion. Merely putting payload at raw input magnitude doesn't repair closure, often damages computation. Tied encoder creates closer raw-bit alignment than untied but no robust endpoint victory. No n1024 launch, no further tuning.
Actual block count unchanged; extra transform charges K coordinates per record per tick (e.g. n256,p128,128 maps =2,293,760 payload-coordinate sign or RMS reduction operations, with RMS squares/sum/sqrt/division additionally counted conceptually), measured wall all bank records in canonical.json. All native raw outputs exactly match archived prior inference; independent verify_canonical.py checks 9,535,488 stage/final labels and score counts. No full repeat neural forward for transforms claimed. Raw stages in canonical_raw.npz.

## Decision
**Cull as breakthrough native method.** This was not a useless negative: dimension-matched write interface learns almost bit-like operand channels and moves native depth boundary relative to old model; it separates early output coupling bottleneck from later state reuse. But both tied/untied lose acquisition on one seed, neither solves n128/p64 or n256/p128, and a generic known sign/magnitude intervention fails ambitious gate. No method novelty established, especially given DiscoLoop prior. A competence-preserving adapter would be a separate design, not justified here just to tune around this failed gate. Keep original stronger result: terminal-only CE learned genuine one-step parallel pointer doubling with externally imposed classical interface/decoder; no autonomous large native generalizer. No new jobs or training. All plans, source, raw stages, weights and checksums retained. Local CPU only.
