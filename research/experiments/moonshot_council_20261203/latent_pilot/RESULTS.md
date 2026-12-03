# All-node powers learned in logarithmic block count, but native latent interface fails to compose

**Result:** train on 8–16 nodes, p≤8; 44,096 parameters, no intermediate labels; three qualified models genuinely learn a one-call pointer doubling operation. One frozen static-key model then executes p=128 on 256-node fresh maps with 126/128 cycle and 127/128 rewired whole maps correct in seven learned block calls, **only when each map is re-encoded from its own predicted prior map**. Native recurrent execution is 0/128. This is not the native moonshot. It is a strong conditional learned-computation witness. External schedule is classical pointer doubling, and conventional exact implementation is hundreds to thousands of times faster. At 1,024 nodes all learned refresh variants fail whole-map correctness. Stop before a new training mechanism.

## 1. Registered native training and exact gate
[PLAN](PLAN.md), actual [source](run.py). Static-key and matched dynamic-key all-node recurrent attention (same 44,096 unique parameters, no pointer mask, no hand-coded lookup). Random 10-bit IDs drawn from entire pool in train, variable n=8/16. p=1 uses zero blocks, p2/4/8 uses 1/2/3 calls; fixed budget T=log2 p is a deliberate strongly structured induction bias, **not learned halting or arbitrary p**. Final output-only CE, not RL. Independent terminal p tasks on different maps, no process states or labels provided. 6,000 ×48=288,000 train maps each; 1,152,000 across four registered arms. Identical per-seed initialization, training identity streams, optimizer and attention/node costs across static/dynamic. AdamW .001, local CPU fp32, actual paired training 34.3–34.8s per arm in parallel. Local smoke 100 updates 0.5s; Trillium SSH/account valid but no GPU required and no jobs submitted.

All native n16 banks exactly 128 independent maps per type and counterfactual changed-answer pairs. Whole map counts:

|Model|p1 cycle/random|p2 cycle/random|p4 cycle/random|p8 cycle/random|p8 changed pair both|qualified|
|---|---:|---:|---:|---:|---:|---|
|static42|128/128|128/128|128/128|120/120|114/128|yes|
|static43|128/128|128/128|128/128|128/120|123/128|yes|
|dynamic42|128/128|128/128|126/127|120/122|115/128|yes|
|dynamic43|128/128|128/128|128/128|115/124|119/128|no (115/128<90%)|

Pair expressions denote counts for the two banks, not denominators. Actual prior released-archive **static sequential pointer** learned controls 42/43/44 (10,224 params; separate training and fixed 16-ID alphabet; relabel identical underlying graph structures) score n16,p8 cycle 92/81/122 of128 whole maps at eight calls per node, changed pair both75/70/119. New native static43 reaches 128/128 using three shared global blocks; different architecture, parameters, task acquisition and compute semantics, no causal superiority claim. All learned baselines compared with exact classical sequential and repeated squaring, [baseline.json](baseline.json). Exact indexed read budget for n node all-powers f^(2^T): sequential np, repeated squaring nT (plus initial records); dense neural attention n²T.

Held-out native frozen whole-map scores (each /128):
|model|n32,p8|n32,p16|n64,p4|n64,p8|n64,p16|n64,p32|n128,p4|n128,p8|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|static42|99|1|124|40|0|0|102|0|
|static43|120|11|128|80|0|0|123|22|
|dynamic42|72|3|113|12|0|0|56|0|

Each qualifies near native, some robust width transfer within trained recurrent depth. **None meet original n64 p16 and p32 gate, no native scale claim or RL suffix launched.**

## 2. Raw held-out recurrence failure: decoding correct is not computation reusable
Predeclared post-qualification [DIAGNOSTIC_PLAN.md](DIAGNOSTIC_PLAN.md), [audit.json](audit.json), [diagnostic_raw.npz](diagnostic_raw.npz). At n64,p16 static43, 83/128 entire maps exactly correct at p8 immediately before fourth call; every one becomes incorrect on the next shared block. Among 1,393 erroneous p16 node outputs, 1,303 have BOTH previous pointer readouts required to compute f^16(i)=f^8(f^8(i)) correct. Thus mere propagation of incorrect decoded pointers is insufficient to explain failure.

One attention head emerges as the native retrieval operator. On same bank static43:

|Call|Requested doubled power|Correct target top1 retrieval in learned head3 /8192|Mean attention mass on needed previous-power pointer|Wrong output nodes|
|---:|---:|---:|---:|---:|
|1|2|8192|.98716|0|
|2|4|8192|.98542|0|
|3|8|8186|.97964|55|
|4|16|8046|.93100|1393|

Among the 1303 wrong p16 outputs whose two previous readouts are correct, 92.3% still have at least one attention head's top1 on the needed previous pointer (mean best-head mass .8526, prior correct readout margin6.16). Correct head retrieval alone is not proof of correct value computation; this is precise behavior, not causal attribution.
[alignment.py/json](alignment.json).

Native exact continuation vs own-output refresh, same weights and number of block calls, first p1 decoded output then each step re-encode previous predicted map (no correct map, no oracle). Matched independent p16/p32 banks:

|Model|n32 p16 native/refresh|n64 p16 native/refresh|n64 p32 native/refresh|
|---|---:|---:|---:|
|static42|1/128|0/128|0/127|
|static43|11/128|0/128|0/128|
|dynamic42|3/128|0/126|0/127|

The refresh branch is not an ordinary latent trajectory. It explicitly calls its trained one-loop p2 model recursively under a classical doubling schedule; every intermediate map derived from its own model predictions only. A separately labelled oracle-input one-step diagnostic attains 128/128 for static43 n64 p16 and p32, but we do not use oracle maps in refresh.

### Frozen causal localization: shared block input representation matters
[Registered plan](CROSS_USE_PLAN.md), [cross_use.py/json/raw](cross_use.json). On all 83 static43 n64 p16 cases whose native p8 readout is exact: let N be actual native p8 hidden vector, F be re-encoded actual predicted p8 map. Keeping static keys fixed, choose query/value/residual inputs independently N/F and run fourth common block. Pure all-N/F verified equal to normal calls, no actual target fed to model.

|Q/V/residual|Whole maps correct /83|Correct nodes /5312|
|---|---:|---:|
|NNN|0|4504|
|NNF|2|4920|
|NFN|3|4993|
|NFF|31|5225|
|FNN|0|4650|
|FNF|2|5078|
|FFN|12|5140|
|FFF|83|5312|

Static42 analogous 50 prior exact cases: NNN0/50; NFF4/50; FFF50/50. Fresh query alone does not cure; fresh value/residual improve, full re-encoded input resolves. Not simply failure of attention addressing. Supports concrete recurrent interface incompatibility; interactions strong, no universal coordinate interpretation.

## 3. Frozen learned operator scales conditionally, then hits a real width boundary
This was newly registered because the actual self-refresh witness passed small gate; [REFRESH_SCALE_PLAN.md](REFRESH_SCALE_PLAN.md). All three qualified checkpoints unchanged. Each bank 128 fresh maps; cycle, successor-swapped same-record changed-answer counterpart, uniform random permutations. Count **whole** maps, no best-seed cherry pick. Native 0/128 every case below. Each cycle + rewired pair is verified separately and both exact counted. Primary own predictions only, no oracle in inference.

|Model|Size,power|Refresh cycle|Refresh rewired|Refresh random|Paired both exact|
|---|---|---:|---:|---:|---:|
|static42|128,64|123|124|124|123|
|static43|128,64|128|127|128|127|
|dynamic42|128,64|118|117|123|115|
|static42|256,64|103|102|101|99|
|static43|256,64|124|124|125|123|
|dynamic42|256,64|78|86|91|71|
|static42|256,128|96|96|95|90|
|static43|256,128|126|127|124|126|
|dynamic42|256,128|80|77|73|69|
|all three|1024,256|0|0|0|0|

Static43 n256 p128 whole maps almost all exact in 7 learned recurrent block calls, 16× longer than training p8, 16× wider than training n16. Node accuracy .99890 cycle, .99988 rewired, .99716 random. n1024 p256 static43 node accuracy .79612/.80136/.82049; other arms much lower. Static43 n1024 p1 decoded input exact all cases, but first learned p2 already creates nonpermutation outputs 89/128, then 128/128 by final p256. Raw first 8 maps at n1024 native and refreshed start identical 8,192/8,192 nodes at p1, 8,181 at p2; p4 native6,850 vs refresh8,162; p8 native1,770 vs refresh8,124; p256 native11 vs refresh6,136. Correctness loss originates already in p2 on crowded unseen labels, then compounds under refresh. Native intermittently correct on tiny complementary subsets (14 nodes at p4; 8 at p8); no evidence a global selector can repair the task.

Leading MAC count per 128 n256 p128 maps: native with all intermediate readouts 21,537,751,040, refresh 21,978,152,960. Both 229,376 block-node calls, 58,720,256 block attention-pair ticks, 67,108,864 decoder pair ticks; encoder calls 32,768 vs262,144. Native only final readout lower 15,900,606,464 MACs. Actual local native trace .680s vs .721s refresh, approximate parallel CPU wall (not stable microbenchmark). Classical NumPy exact repeated squaring .000975s and 229,376 indexed reads, sequential .01546s and4,194,304 indexed reads. Neural model has no classical work/speed advantage. At n1024 p256 ~261B leading MACs refresh vs classical1,048,576 indexed reads; 8.93s vs .00437s. Also stronger trivial hybrid: decode model's own p1 map then classical sequential/jumping over this learned map. Static43 and dynamic42 achieve **128/128 whole maps at n1024 p256** on every bank, static42 122/122/124. This directly exposes warmup's learned reading skill and culls an algorithmic superiority claim. Actual old learned model supports only fixed16-label alphabet and cannot fairly run 1024-node extension.

## 4. Proposed terminal-only model-owned affordance: don't launch yet
If a future exact experiment justified a model deciding whether its natural recurrent state is sufficiently reusable or to re-enter its own input representation, the action would be RETAIN or RE-ENTER at each global call, no prespecified intervention point, conditional on its own state. RE-ENTER uses only its own decoded current map, never known intermediate truth. Charge actual re-encode/readout/token work, fixed target and loop bound, terminal whole-map verifier. Compare native, always re-enter, same-count fixed/random schedules, confidence baseline, compute-matched, plus classical permutation-consistent decoding of learned logits as a strong control because native maps must be bijective. No process labels. A headroom criterion is essential: frozen schedule enumeration on tiny disjoint cases must exhibit near-perfect complete maps where both always-native and always-refresh fail, by finding complementary retained computations rather than oracle label repair. Enumeration only diagnostic, never train selector on oracle schedules. Current data fail rationale: small-width always-refresh already near-ceiling, n1024 p2 readout errors appear before retain/re-enter can differ, later native mostly catastrophically worse. A model-owned global selector cannot be presumed to solve first-call crowded-label retrieval errors. No new training/selector launched. Directly document this as a **learned local operator with externally imposed reusable interface**, not a native latent generalizer.

## 5. Evidence scope, integrity and operations
Native all endpoint predictions replay exactly from stored weights, model SHA and both paired full training identity streams independently reconstructed; all native/OOD target labels independently computed via scalar dictionary-like iteration. Frozen scale 12 fresh banks ×3 endpoint raw predictions individually checked by independent cycle-decomposition verifier, all whole/node/counterfactual counts reproduced and own-input hybrid verified; first and final trace consistency. [audit.json], [verify_scale.json], raw npz. No full second neural-forward replay for scale panel claimed, but every label and result count independently checked. Native trace source, all output arrays and compact checkpoint weights retained. No learned target on held-out, no intermediate model instruction. All native CE acquisitions not RL; terminal RL proposed suffix never qualified by stated gate. No added method/no training after observed failure. No GPU/CPU cluster jobs (job ID N/A), all local ARM. SSH def-zhijing verified; no allocation. SHA256SUM inventory includes exact files, raw prediction arrays ~9MB per scale endpoint; full per-example training identity NPZ ~9MB each, reconstructible from seed. If omitted from Git size reasons, keep local provenance exact hashes; compact raw summaries/checkpoints still tracked. 

## 6. Final width-boundary classical decoder control: collision error dominates first doubling
Registered after scale failure ([ASSIGNMENT_PLAN.md](ASSIGNMENT_PLAN.md)), first16 of each prior n1024 cycle/rewired/random bank for each qualified checkpoint, 144 maps, p=2, native input logits. No oracle labels passed to Hungarian-family maximum-weight assignment; output constraint is the existing task property that f is a permutation. Solver receives raw logits only, maximizing sum over a bijection. No recurrent state changes, no new training, no schedule experiment.

|Model|Greedy cycle/rewired/random /16 each|Assignment cycle/rewired/random /16 each|Total wrong nodes greedy→assignment (49,152 nodes/model)|
|---|---|---|---:|
|static42|0 / 0 / 0|16 /16 /16|254→0|
|static43|6 /6 /8|16 /16 /16|42→0|
|dynamic42|0 /0 /0|16 /16 /15|910→2|
|All|20/144|**143/144**|**1206→2**|

Every assigned map verified bijective. Score inequalities greedy independent optimum ≥ assignment optimum ≥ exact true permutation score verified retrospectively for every map. For all overlapping first8 cases, greedy predictions equal original native archived first p2 readout exactly. Independent scalar f(f(i)) and two separate exact vectorized methods agree on every label. Local SciPy 1.17.1 CPU solver ~0.06s per16 maps, measured in separate persistent worker reading logits only; assignment adds real overhead, not equal compute or learned method. Raw arrays of predictions, exact outputs, logits selected at greedy/assignment/truth rows and objective sums in [assignment_raw.npz](assignment_raw.npz)/[assignment.json](assignment.json); no bulk full score matrices tracked, reconstruct from same frozen model/record bank.

Interpretation correction: at n1024 the first-call width boundary is *mostly independent decoding collisions* on this prespecified subset, not complete failure of represented local pointer doubling. Model already gives almost perfect globally consistent ranking. This does NOT establish repeated assignment-refreshed p256 solves or autonomous latent generalization; explicit classical bijection prior is strong and known, not proposed new architecture. Classical exact pointer jumping still much cheaper. No training launched; the follow-up below tests only this concrete decoder witness. The retained finding is conditional neural operation plus strong classical decoding interface.

## 7. Final conditional 1,024-node, 256-hop experiment: assignment-refresh
Registered only because §6 revealed a new concrete first-stage decoding rescue, exact same 144 fixed cases, all three frozen checkpoints, no tuning or new training ([ASSIGNMENT_SCALE_PLAN.md](ASSIGNMENT_SCALE_PLAN.md)). Re-encode the model's OWN maximum-weight permutation assignment at every power, starting with its own p1 readout and applying the same trained one-loop p2 block eight times. Each assigned output is fed back as successor table for the next doubling. All solver inputs are current learned logits only; true outputs used only for checking and reporting. External classical schedule and permutation constraint explicitly supplied. Controls: native eight calls then final assignment once; original greedy self-refresh; hybrid own p1 decode plus exact classical exponentiation.

|Model|Native final assignment /48|Greedy refresh /48|Assignment-refresh cycle/rewired/random /16 each|Total correct nodes /49,152|
|---|---:|---:|---:|---:|
|static42|0|0|16 / 16 / 16|49,152|
|static43|0|0|16 / 16 / 16|49,152|
|dynamic42|0|0|13 / 14 / 8|48,428|
|All|0/144|0/144|**131/144**|**146,732/147,456**|

**Both independently trained static-key checkpoints execute exact powers on all 96 tested large maps, at every one of nine output stages (p1,2,4,...256), not merely final correctness.** Dynamic-key partial errors emerge at p4 for cycle, p64 for rewired, p2 for random; all intermediate trajectories and failures retained. The native network with the strongest final assignment correction achieves 164/147,456 correct individual p256 outputs, essentially chance (native greedy157); single final decoder repair cannot compensate for recurrent interface failure. Greedy refresh54,512/147,456 individual outputs, no whole map correct. Assignment-refresh146,732/147,456 individual outputs. Hybrid classical composition of learned **p1 assignment** solves all144 exact; using greedy p1 solves140/144. Exact classical solver still perfect and vastly cheaper; no claim of better algorithm or autonomous learned organization.

Work per16-map bank: same 131,072 learned block-node calls/134,217,728 attention pair ticks for native and assignment-refresh; native final-only encoder node calls16,384 and decoder/assignment entries16,777,216; refresh encoder147,456, decoder/assignment entries150,994,944 and 144 assignment solves vs native16. Across all144 maps measured model forward6.66s native /7.47s assignment-refresh (excludes preprocessing/IPC), SciPy assignment28.23s native final /5.07s iterative (diffuse native logits much slower to solve, not a fair speedup claim). Classical true-map pointer jumping needs only 1,024 ×8 indexed reads per map plus initial map; our learned dense attention + assignment costs orders of magnitude more.

Independent [verify_assignment_scale.json](verify_assignment_scale.json) validates all1,327,104 stage labels (sequential gather independent of cycle-decomposition labels), every output assignment bijection, every stage and control score, hybrid exact composition. [assignment_scale.json](assignment_scale.json), [assignment_scale_raw.npz](assignment_scale_raw.npz) actual full maps at every stage. No retained full dense logits needed; reconstruct from frozen weights and raw inputs, objective max assertions all passed using same score matrix. All final failures count. This final result strengthens **learned operator competence** and reveals two separate interface bottlenecks (latent recurrent reuse and rowwise decoding), not a new training method. No further runs, no GPU/cluster jobs.
