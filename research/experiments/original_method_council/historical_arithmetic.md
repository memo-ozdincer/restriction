# Historical arithmetic and NAND: the model learns conditional dependencies, not just arithmetic values

2026-12-02. Discovery-first frozen diagnostics, executed locally on CPU. [Registered hypotheses](historical_arithmetic/PLAN.md), [replay code](historical_arithmetic/audit.py), [raw node records](historical_arithmetic/nodes.json.gz), [summary](historical_arithmetic/summary.json), [partial certificate](historical_arithmetic/partial_certificate.py) and [results](historical_arithmetic/partial_certificate.json), [corner probe](historical_arithmetic/corner_probe.py), [arithmetic trace](historical_arithmetic/addition_trace.py) and [raw paired arithmetic outputs](historical_arithmetic/addition_nodes.json.gz). No training, new model selection, or updates. All original weights, task generators and verifiers unchanged.

## 1. An actual NAND training rollout, not an inference reconstruction

Historical `noise_integrity_audit/captured/tiny-noise30.json`: exact training replay of seed42 update2000, group3. The common tree has seven nodes, root truth 1, complete truth order `[1,0,1,1,1,0,1]`. In this group seven successes and one failure supply reward differentiation. The failed item is row19, successful row16 (same actual task/input). The two sampled root states differ drastically:

| Recurrent tick | row16 decoded nodes | row16 root h | row19 decoded nodes | row19 root h |
|---|---|---|---|---|
|1|1111110|(-.712,-.912)|1100110|(-.613,-.104)|
|2|1011111|(.167,-.669)|0110101|(1.259,-.075)|
|3|1011101|(-.934,-.386)|0011101|(.728,.879)|
|4|1011111|(-1.061,-.857)|0011101|(-.067,.664)|
|5|1011111|(-.969,-1.206)|0011111|(.491,1.233)|
|6|1011111|(-.884,-1.293)|0011101|(.347,.196)|

Terminal true-root probabilities .999423 vs .123850. The root's actual children are indices 1 and 4. Both children decode correctly from tick3 onwards in BOTH rollouts, yet row19 never recovers the correct root. Row16, importantly, remains successful with a wrong decoded leaf at tick6. This is not a pure random output-action miss, nor is it evidence that imposing correct intermediate decodes would help. Noise perturbs hidden variables outside the *clean* theorem's small error budget, so the certificate below does not apply to these training states. The trajectory-specific distinction between decoded logical truth and actual computational usability was present during acquisition.

## 2. What the historical 15+5D result actually proves

The previous [`CERTIFICATE.md`](../noise_nand_timing_certificate/CERTIFICATE.md) is a theorem about one genuinely trained **22-parameter** width2 noisy-RL checkpoint (SHA-256 `f8cde69bc05342072548f4b96381ccb287a77ebc3a5b51f80c86fbbd71d0bf40`), not a designed symbolic network. Root-only terminal reward, shared two-dimensional recurrence, six ticks on small expression trees during training. Affine update uses self hidden and sum of child hidden, plus leaf/gate observation, then tanh. All stored binary32 coefficients are converted exactly to rational numbers. Rational interval affine arithmetic and monotonic exp bounds provide outward-rounded tanh, admitting arbitrary additive per-coordinate update error <=1e-5. Global invariant box `[-1.00002,1.00002]^2`, five specific invariant boxes (`L0,L1,G00,G01,G11`) separated by actual sign of readout. Leaves enter by 5 or 15 ticks. For all 25 ordered child-region pairs, target gate region invariant and entered within 3, 5 or 4 updates according to input classes. Depth induction covers any finite acyclic DAG with repeated operands and fanout by `15+5D`. Numerical binary32 implementation guarantee remains conditional exactly as original. Greedy, not sample guarantee.

The non-obvious part: even a logical bit is not encoded by one latent centroid. Two different zero regions and three one regions, including distinct classes for predecessor truth patterns, were necessary for the original box certificate. Native recurrence did not receive class labels. The old theorem bounded computation by syntactic depth, but historical ripple adders often settled much sooner. **The new diagnostic asked whether actual execution uses conditional dependence rather than blindly waiting for every predecessor.**

### Raw achieved behaviors

Replayed three existing fully matched archived banks (64-bit prefix/ripple, 8-bit multiplier), four policies across two panel shapes, exact original 2-example chunk and archived 8(D+1) horizon. Asserted every tick's archived aggregate gate and output counts byte-for-integer exact (not just final success). Saved each individual truth, first correct tick, last incorrect tick, graph and recursive logical certificate depth. Finite-window durable correctness means `last_wrong+1`, not a theorem about infinite time. The recursive sufficient proof-depth starts leaves at 1; if any NAND operand is zero, take earliest sufficient zero-child depth+1, otherwise take max+1. It is not a universal causal lower bound because graph dependencies may correlate, and early correct readout can be a lucky guess.

Some striking individual gates:

| Policy, graph, operand/node | Children values | Child syntactic depth+1 | Child durable ticks | Parent durable tick |
|---|---|---|---|---:|
|22p noise42, ripple64, row4 gate568|0,0|4,120|2,35|3|
|22p noise42, ripple64, row2 gate283|0,0|4,44|2,23|3|
|593p noise45, multiply8, row6 gate1164|0,1|38,62|8,85|9|
|593p noise45, multiply8, row9 gate1127|0,0|58,30|80,6|7|

These isolated examples motivate a causal check; not definitive on their own. On all three banks, width2 noise42 has every gate settled in the observed window. For controlling-one outputs where parent and both children settle, count parent settling *after* at least one zero child and *before* other child. Width2 noise42 414/9,495 (ripple), 3,183/26,967 (prefix), 2,067/12,924 (multiplier), versus fixed42 39/3,482, 163/17,077, 15/7,515 (the fixed denominator is smaller as many gates never settle). Matched comparisons across different inputs of the same graph/node remove static topology: Pearson correlation of paired input differences in durable timing vs paired logical certificate-depth difference is .634/.774/.765 noise42, −.041/.060/.228 fixed42 (ripple/prefix/multiply). These are deterministic in-bank descriptive correlations, not independent samples or a significance test.

Negative case important: width16 noise45 yielded zero such strictly-between events on ripple64 despite perfect final gate correctness and did so on prefix/multiplier. Its leaf decoding is often inaccurate, and timing need not follow a particular human-readable hidden interpretation. Do not generalize the exact two-dimensional theorem to it.

## 3. New exact short-circuit theorem for the archived learned NAND policy

The frozen exact checker found that **one settled logical zero is sufficient to ensure the learned parent computes logical one while its other child is arbitrary and need never settle.** The proof uses the original global and zero boxes and original error budget. For each `L0` or `G11` zero class, iterate exact parent interval from full box twice, allowing: the first child anywhere in its specified invariant box at each tick; the other child anywhere in full box at each tick and arbitrary initial parent state. Two-step image is invariant; exact lower bound on logit1−logit0 is >.17:

| Known zero | Two-update invariant parent box lower, upper | Certified margin |
|---|---|---:|
|L0|(-1.0000088064,-.9989180635),(-.9281801113,.3183417254)|2.3755352288|
|G11|(-1.0000058361,-.9998654459),(-.5141577415,-.3841507743)|3.6290610306|

The rounded table is for readability; full exact rational endpoints are in partial_certificate.json. Independent exact assertions verify containment, lower < upper, invariant image, and readout sign. The original numerical-scope qualifications still apply. This certifies **causal sufficiency** even if the other branch is wrong, unavailable as a valid Boolean representation, or arbitrarily changing (within the global box). Nothing in the network's action space instructed it to implement a short-circuit NAND rule. Note: this proves correct output despite arbitrary other child, not that the recurrent program skips computing that other child, allocates less FLOPs, or consciously decides to ignore it.

### Can early true readouts themselves be composed?

Follow-up triggered by the positive exact result, not a blind scale run. Tighten each early invariant box for six instead of two updates, producing four new one classes. Test 30 class pairs against original G11/G01 invariant boxes and strict readout margins. 29/30 pairs have certified downstream readout, but only 11/30 enter the standard target class. Example: taking two six-step `P6L0` classes leads to standard certified G11 in 3 updates; two two-step `P2G11` classes cannot be certified correct by the present coarse rectangular propagation after 50 ticks. **A failed certificate is not evidence of failed computation.** All 640 constant-corner combinations across the four partial classes and four arbitrary parent-box corners actually produce correct zero logits by 50 ticks. Worst margin −.72677 on P2G11-P2G11. Corner points may be unreachable in native recurrence; no universal proof follows. Do not infer a shortened global induction bound from local success alone. This is a precise, miniature example of why correct decoding and *guaranteed* composability are separate questions, including the possibility that observed computation exceeds our proof machinery.

## 4. Arithmetic: actual 5→256 trajectories and conditional overwrite

Original training uses width≤5 with six ticks, whole-word terminal reward. Individual arithmetic training rollouts were not retained in the inspected artifacts, so this section is a frozen exact replay of archived evaluation inputs, not a historical training trace. The historical width16 recurrent addition policy is not a learned 256-bit array; same shared parameters and same update each cell at inference. For selected successful ordinary seed43 checkpoint, fixed vs .3 hidden-noise continuation stream0. Replayed all 64 matched generated and overridden pairs from `noise_full_adder_mechanism` and all 160 archived width256 inputs from `noise_addition_selected/frozen_long_width.py`. Checked original input hashes and all saved aggregate greedy/sample denominators exactly. Full individual outputs and auxiliary hidden-state distances stored, not just aggregate. Position naming: cell1 holds output bit0, cell9 holds bit8, cell33 holds bit32, final carry is bit64 for 64-bit operands. Bitstrings are LSB-first.

### Generated pair0: ordinary transiently transports a difference, then erases it

Same input words and carry-in except at cell9, one pair member has `(0,0)` and other `(1,1)`. Remaining cells propagate. Correct sum outputs differ in bits9–64 inclusive.

| Policy/tick | Wrong bits first/second word | Missed required differences | Hidden L2 difference cell64 |
|---|---:|---:|---:|
|fixed / 6|10 / 46|51|0|
|fixed / 32|34 / 17|49|0|
|fixed / 64|49 / 1|48|6.8442|
|fixed / 128|57 / 1|56|0|
|fixed / 256|57 / 1|56|0|
|noise30 / 6|42 / 13|51|0|
|noise30 / 32|30 / 0|30|0|
|noise30 / 64|15 / 0|15|0|
|noise30 / 128|0 / 0|0|6.9888|
|noise30 / 256|0 / 0|0|6.9888|

At tick32 fixed hidden difference at cell32 is 7.45, and at tick64 a wave has reached cell64. Later the trajectories become *exactly identical* downstream. This is more specific than 'ordinary does not learn propagation': it learns a transient propagation wave but cannot retain the different internally generated carry.

### Shared overwrite pair0: useful computation selectively forgets, rather than universally remembers

Again one local difference at cell9, but shared generate/kill cell33 overrides the carry. True sum differences only in bits9–32. At tick256 noise30 both entire outputs correct, no false/missed dependence. Pair hidden L2 differences:

|Cell|9|10|32|33 (overwrite)|34|35|40|64|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Noise30|6.863|6.789|6.989|3.776|.162|.021|0|0|
|Fixed|.698|.159|0|0|0|0|0|0|

The noise-trained computation preserves exactly the long logical distinction until overwrite; hidden differences linger a few cells but output difference stops correctly. Fixed misses all24 required differences even BEFORE overwrite, despite later correctly ceasing differences. Across this specific paired bank noise30 63/64 complete pairs correct, fixed 0/64; direct unsupported claim 'ordinary retains stale carry' is wrong for this concrete case—it loses a needed carry early. Neither mere state stability nor maximizing all information retention is the computational goal.

### 256-bit raw trajectories: native-horizon ordinary can be better, and opposite carry can be slower

Width256 random input row0: outputs at 6 ticks ordinary only four incorrect bits vs noisy nine. After 16 ticks ordinary has 90 wrong and noise zero; at1024 ordinary has125 wrong, noise zero. This single full 257-bit output shows what longer rollout does, rather than just end-score. It is a native short-span solution destabilized by extending computation.

Width256 balanced row88: final 255 cell pairs complementary (one internally generated carry in cell1), both policies achieve correct whole word by tick256; ordinary errors 222→172→154→122→80→0 at ticks6/16/32/64/128/256. Noise reaches zero by64. This is an **unpaired** case; since causal propagation through255 cells cannot complete by64, early correct whole word does NOT imply actual propagation that fast—a default guess can align. On all-propagate row128 with opposite carry-in, noise takes until tick512 and is temporarily worse than ordinary (noise errors219,220,227,215,177,103 versus ordinary29,136,119,91,54,4 at ticks6..256); both ultimately correct. This is why the generated/overridden paired intervention above is essential for the learned-operation claim. No blanket speed advantage asserted.

## 5. What method might follow? Generate, then veto

- Let the learner execute with some independent computations genuinely unresolved (not random hidden perturbations), then resolve those branches under unchanged verifier. **Veto as broad method**: explicitly asynchronous neural reasoning/message passing, [Asynchronous Algorithmic Alignment With Cocycles](https://proceedings.mlr.press/v231/dudzik24a.html), [Asynchronous Neural Networks for Learning in Graphs](https://arxiv.org/abs/2205.12245). The new exact certificate is useful for discovering learned causal sufficiency, not a novelty claim for asynchronous training.
- Model chooses which operands it need not query, receives original reward with unobserved branches sampled afterward. **Veto**: active feature acquisition/partial-observation planning and lazy evaluation; verifying arbitrary completions is also a robust objective, not unchanged verifier. It invites optimizing a human-created independence metric.
- Teach a representation by forcing equivalence to alternative computational histories or awarding correctness of intermediate bits. **Veto**: consistency supervision, latent stitching and semantics intervention; actual training rollouts above demonstrate why decoded intermediate truth is insufficient.
- Replace a downstream input with any possible state in the current computationally certified class and demand same output. **Veto**: robust training/adversarial perturbation and certification, precisely another noise-adjacent regularizer, rather than a new native degree of freedom. Also dependence on the researcher's box construction is contrary to the original philosophy.

**No new training mechanism clears originality here.** The discovery *is* strengthened: the frozen model trained on tiny instances has learned conditional causal sufficiency, not only invariant logic; arithmetic learned when to propagate AND when to erase a computational distinction. If we want a genuinely novel environment, search for native opportunities to discover sufficiency and controlled forgetting without prescribing which information matters, and distinguish this from asynchronous scheduling. The original goal, verifier, and intermediate opacity stay intact. The exact local result is a new mechanistic finding from raw historical policies, not inference that a particular future intervention will help.

## 6. Nonlinear RPS/min composition: actual incompatible correct intermediate representations

A second frozen observation is stronger than the inconclusive NAND rectangle closure. Historical homogeneous-only training on one shared operator network (min and cyclic nonassociative RPS), then native mixed depth2 evaluation. We chose first seed where both fixed and noise RL phase1 endpoints jointly qualified (172; both nine primitive entries per op correct and high homogeneous depth3 competence), and compared both historical homogeneous and mixed continuations. No new training. [Registration](historical_arithmetic/PLAN.md), [script](historical_arithmetic/mixed_trace.py), [raw matched cases](historical_arithmetic/mixed_nodes.json.gz).

Original exhaustive mixed depth2 input bank 486 cases, original 6 ticks; exactly matched historical hashes and gate/root greedy counts for all six saved policies. Unroll clean native update to tick30. Match every pair where precisely one nonroot operator tag flips (within original mixed bank), leaves unchanged, **all oracle node labels unchanged**, 180 pairs. Require both direct children decode correctly in both versions, then see whether root correctness differs. To distinguish latency or parent hidden-state history from the actual inputs it receives, start the *same* fresh zero parent hidden state with each pair's final child vectors clamped for 30 updates, unchanged root operator, unchanged weights. This is an intervention only for diagnosis, not an actor trajectory or a training reward.

### The raw pair that surprised us

Noise30 phase1 seed172, archived exhaustive rows19 and181, root min, leaves `[0,2,0,1]`. Row19 left child min, row181 left child RPS; right child RPS in both. The RPS table used here gives RPS(0,2)=0, RPS(0,1)=1. Therefore both expressions equal **min(0,1)=0**:

- Row19: `min(min(0,2), RPS(0,1))`.
- Row181: `min(RPS(0,2), RPS(0,1))`.

Both 7-node true values (root first) `[0,0,0,2,1,0,1]`. At recurrent tick2, both rows decode correct left and right children. From tick3 all the way through30:

|Row|Root decoded|Left decoded|Right decoded|Root correct?|
|---|---:|---:|---:|---|
|19|0|0|1|yes|
|181|1|0|1|no|

The actual right-child hidden vector is *identical* across rows, and all leaf vectors identical. Only the left operator tag was changed; actual left hidden output L2 difference=2.611975, despite both decoding logical zero. Root hidden difference=4.677670. The exact binary32 child-vector values for both expressions are preserved in the corresponding raw-record `clamped_child_vectors` field. With actual left/right vectors at tick30 clamped into otherwise identical freshly zero-initialized parent cells, **row19 predicts 0 every one of 30 ticks; row181 predicts 1 every one of 30 ticks.** Thus the same learned MIN parent computes different answers given semantically equivalent, correctly decoded operand representations produced by different learned operations. This is neither additional settling time nor inherited parent state nor loss of decoded child correctness. It is an actual causal computational-interface failure, not simply a failed formal bound or a hidden distance metric. This specific noise-trained model has acquired **stable incompatible computations** while homogeneous training never jointly demands they be reusable in this way.

### Contrast other trajectories, not broad noise claims

|Historical policy (same seed)|Root good at 6 /486|Eligible pairs at6|Different root correctness at6|Clamp retains correctness difference at6|Root good at30 /486|Eligible pairs at30|Different correctness at30|Clamp retains difference at30|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|fixed phase1|452|180|24|4|415|160|20|0|
|fixed phase2 hom|452|180|24|0|381|140|16|0|
|fixed phase2 mixed|486|180|0|0|400|160|0|0|
|noise30 phase1|442|180|16|12|438|180|12|12|
|noise30 phase2 hom|446|180|12|12|446|180|12|12|
|noise30 phase2 mixed|486|180|0|0|486|180|0|0|

Each eligible pair has both operands correctly decoded under both tags. Denominator may decrease at tick30 because a child can become wrong. Fixed phase1's 20 tick30 differential failures do *not* survive fresh-root clamp, implicating timing/parent history or dynamic child state rather than final clamped representation. Fixed mixed endpoint has perfect native six-tick mixed performance yet falls to 400/486 if allowed 30 ticks. Noisy homogeneous endpoint produces stable WRONG composition, and extra homogeneous training fails to remove 12 causal interface mismatches. Mixed training already practiced these interfaces, and both historical mixed noise30 cases are solved; no claim mixed exposure is new as a method. This is one prespecified seed-level mechanistic diagnostic. It strongly distinguishes conditional computational compatibility from a generic stability metric, and directly connects to the unexpectedly reusable final block in the prior council. Stability can make the wrong interface particularly permanent. The original native terminal verifier does in fact distinguish the two actual full mixed computations if the mixed cases become available, without any semantic target on the child vector.
