# Model-owned state interchange and latent function compilation

## Decision

**Keep the specific causal result, cull as breakthrough method.** Matching a model's own high-confidence decoded successor and exchanging hidden states across independent histories during terminal-reward training can strongly improve native reuse beyond the trained program length. Exposing it to older such states further extends some horizons. Both fail the prespecified n64 length32 native gate, and the expensive-looking direct longer-target baseline actually wins at lower measured training wall time. Own discrete carry dominates every long native arm. This is an informative negative against our hypothesis that training on longer internally generated states is a cheap substitute for solving long desired trajectories when the latter are already learnable.

## Task, control, and prior art

Each task is a program of independently drawn arbitrary permutation maps, with random 10-bit key labels. All source queries are unknown during program compilation; each row's opaque latent code composes the full map and only final readout returns source→destination answers. This tests richer function storage than a single entity token, but row-indexed memory and program order are externally specified, not invented scheduling. A 44,096-param previously terminal-CE trained static43 pointer-squaring model initializes every arm; new training uses sampled exact terminal-query rewards only, no intermediate supervision. A genuine classical array evaluator is exact and vastly cheaper; the neural consequence would be native OOD execution and reduced decoder calls relative to neural discrete carry.

Recent direct overlap was found: [Buitrago Ruiz & Gu, ICML 2025](https://proceedings.mlr.press/v267/buitrago25a.html) study unseen recurrent-state distribution and pass prior sequence states to later inputs, showing strong long-context gains. [Geiger et al., ICML 2022](https://proceedings.mlr.press/v162/geiger22a.html) use interchange interventions during training with aligned causal-model variables/counterfactual targets. Our narrower variant pairs only model-owned matching readouts to retain the *original deterministic terminal goal*, and uses ordinary terminal sample rewards rather than supervised causal intermediates. State exchange/exposure itself is not a novel method.

## Frozen cross-map audit

Prior native self-squaring failure contrasted with frozen independent-map cross recurrence. At n16 4 arbitrary maps, 64/64 exact whole maps and changed-last-map pairs from unchanged weights, even without intermediate decode. But at length8 only7/64 original maps,4/64 pairs; length16+ zero. At n64 length4 53/64,53 pairs; length8+ zero. Greedy own re-encoding solves all but one n64 length64 map, pair-swap carry all64 across all panels. On additional independently drawn nonbijective near-permutations (rank n-1 each primitive; do not use permutation decoder) frozen native at n16 length4 63/64, length8 15, length16/32 zero; greedy carry exact all64. At n64 length4 44/64, deeper zero; mean final image ranks60.17/56.80/51.06/42.64, so not trivially all collapse.

### Raw failure before semantic query loss

Frozen n16 first error on independent audit bank at age4: certified head3 queries all1,024 rows correctly but terminal decoder gets4 wrong. One complete trajectory (source row index in `frozen_local/asymmetry.json`):
- age2: head address0 correct, resulting readout12 correct;
- age3: head12 correct, resulting readout0 correct;
- age4: head0 correct, resulting destination truth1, readout2 wrong (query margin13.1293);
- age5: head1 still correct (previous readout2 wrong), resulting readout10 correct (margin0.08364);
- age6: head10 correct, destination7 correct.

So own discrete readout is not a universally faithful semantic state: a later native transition can recover even after the answer interface reports wrong. No implication that all wrong readouts hide correct computation. Later norm rises and attention margin/accuracy deteriorate: n16 age2 norm6.13 all1,024 head queries correct, age8 norm10.30 with948 correct, age16 norm17.83 with316 correct. n64 age4 still4094/4096 head queries but17 rows wrong despite correct query; age16 head correct214/4096. Geometry and age correlate; do not infer norm is sole cause.

### Independent computed operands: query vs value role
Both prefix maps computed in native hidden code, no intermediate oracle. Each own greedy output is either re-encoded fresh or left raw, then one block composes query and value operands. Conditioning on both prefix own readouts exact is diagnostic only, no oracle accepted by method.

| n, prefix length | eligible /64 | native Q, native V | native Q, fresh V | fresh Q, native V | both fresh |
|---|---:|---:|---:|---:|---:|
|16,2|64|64|64|64|64|
|16,4|63|37|59|53|63|
|64,2|64|64|64|64|64|
|64,4|42|0|16|5|42|

For n64 L4, raw query head3 exactly selects all addresses on32/42 eligible maps; fresh query42/42, yet only5/42 output maps exact with raw values. Both roles can fail independently, and preserving fresh values helps more than refreshing just queries on this bank. L8 zero eligible, no claim. All unconditional results saved. This distinguishes address selection from representing computed values as usable operands.

## H100 first training fork (1479379)

500 shared ordinary warmup updates, then 2,500 updates each. Both B64, 16 queried rows/program, K32 categorical proposals per query, exact scalar terminal reward, group-centered sampled policy gradient (not PPO). Both 81,920,000 proposals, same map identities, same indexed action uniforms. Exchange between different same-age histories within batches only when source row and own predicted address identical and both confidence≥.8; no true prefix used; gradients route through selected donor. Ordinary comparator computes same candidate grouping but does not exchange. Exchange actually substitutes2,515,399 rows (~49% eligible interior slots), ordinary would group2,515,205 but no substitutions.

| endpoint shared ID set per panel | original ordinary | own same-age exchange | strongest discrete carry |
|---|---:|---:|---:|
|n16 L4|64|64|64|
|n16 L8|50|64|64|
|n16 L16|2|56|64|
|n16 L32|0|0|64|
|n64 L4|47|64|64|
|n64 L8|0|63|64|
|n64 L16|0|11|64|
|n64 L32|0|0|64|

All denominators64; changed-pair exact for exchange n16 L16=55/64, n64 L8=63, L16=11. Full final-swap readouts and controls in raw files. Branches trained near ceiling: ordinary81,895,819 successes/5,999 informative mixed groups; exchange81,915,547/4,117 mixed groups. Better OOD did NOT require more mixed groups. n64 L8 fresh trajectory audit gives63/64 exchange vs2/64 ordinary, head3 query exact64 vs7, mean norm6.6 vs7.6. n16 L16 second bank14/64 exchange vs0 ordinary, not56: absolute accuracy depends on shared key set. Independent-key evaluation follows.

Slurm H100 def-zhijing debug, 1m37 elapsed, successful exit. GPU source/checkpoints synchronized; local raw audit CPU PyTorch2.8.0.

## H100 older-state follow-up (1479388)

Starting identical prior exchange endpoint with fresh equal AdamW states, 1,000 updates each, target4 for both donor arms. Every donor arm computes independent raw program16 with detached hidden states at all eligible ages; same-age considers age2/3 only, cross-age considers ages1/2/3/4/8/12/16 uniformly among eligible ages. Same own output+source row/confidence threshold, no oracle. Direct baseline target16 independent programs from same endpoint (more backprop calls, no donor bank). All arms 32,768,000 terminal proposals.

Cross-age old donors are genuinely used: actual counts age1/2/3/4/8/12/16 =146,149 / 146,135 / 146,256 / 145,941 / 147,178 / 145,928 / 145,895. Same-age uses503,529 age2 and502,873 age3. Cross-age reward successes32,702,649 with4,888 mixed groups; same-age32,763,539 with1,066; direct32,732,911 with6,063. Thus there is meaningful exploratory terminal signal, not artificial intermediate reward.

| endpoint original shared-set panel | same-age donor | cross-age donor | ordinary direct16 |
|---|---:|---:|---:|
|n16 L8|64|64|64|
|n16 L16|51|62|64|
|n16 L32|0|19|64|
|n16 L64|0|0|0|
|n64 L8|62|50|64|
|n64 L16|14|53|64|
|n64 L32|0|0|48|
|n64 L64|0|0|0|

All denominators64. Changed-pair cross n64 L16=53, direct n64 L32=47. Both donor arms 192,000 train block forwards with backprop and960,000 donor inference-only forwards, direct960,000 train block forwards with backprop. Direct potentially more tensor FLOPs (backprop) but actual training wall time19.19s vs26.89s same-age /38.86s cross-age: Python matching and host synchronization costly. No computational advantage. Every endpoint's strong own-discrete pair-swap carry retains64/64 at n64 L32/L64, so native hard gate not met for any intervention. Do not launch n256 or more training.

Slurm H100 def-zhijing debug, 2m03 elapsed, successful exit. Remote directory `/scratch/memoozd/rrl/consequence-latent-exchange-20261203`. Full compact output fetched. Site wrapper requires no explicit --mem; initial rejected submission had no allocation, corrected script archived. Independent raw verifier checks saved terminal and intermediate label arrays, changed-pair counts, and sampled same-age matching exactly. The follow-up donor matching recorded source IDs/age/index and recipient own confidence; donor own readouts used in implementation but not independently replayed from every historical weight.

## Limitations and decision restated

- No evidence of novel general algorithm. Specific variant model-owned equivalence is interesting but close prior art; stronger ordinary target16 wins.
- Query-late whole function representation is meaningful but architecture gives row-indexed memory. No autonomous scheduling or complexity improvement over classical array operations.
- Terminal reward acquisition is a continuation from CE-trained checkpoint, not from scratch.
- Matching conditions use model own readouts, not causal proof of semantic equivalence; some swaps may be false. No verifier labels used to match.
- Shared-ID-set panel counts are conditional on one universe per setting; the additional independently varied-ID test resolves this confound. No claim universal.
- One prespecified seed was enough for concrete discriminating failure; do not spend on replication or more training.

## Independently varying key sets

Each map instance now has its own independently drawn 10-bit key set. Same models/commands/verifier; genuinely new key universe. First two endpoints run full L4..64; later endpoints run the four discriminating panels. Results below confirm intervention effects but lower some large scores.

| fresh independent key sets | ordinary4 | same-age exchange | same-age donor | cross-age donor | direct16 |
|---|---:|---:|---:|---:|---:|
|n16 L16|1|50|47|60|64|
|n64 L8|2|62|63|53|64|
|n64 L16|0|3|2|31|64|
|n64 L32|0|0|0|0|23|

All denominators64. Changed-pair counts respectively at n16 L16=1/49/46/60/64, n64 L8=2/61/62/52/64, n64 L16=0/3/2/31/64, n64 L32=0/0/0/0/23. Both independent and original banks show stronger direct ordinary long training. No further investigation necessary in this direction unless a target has independently demonstrated long-trajectory reward starvation; then use this result as a concrete hypothesis rather than assume benefit.

**Final disposition: STOP.** There is a real latent-state substitution effect under terminal rewards, but no important consequence yet, strong overlap with state-passing literature, ordinary direct longer-target training wins on both banks, and discrete carry remains exact at the tested scales.

### Final parent-proposed consequence test
See [RELABEL_RESULTS.md](RELABEL_RESULTS.md): relabel arbitrary incorrect opaque long-donor functions as new starts, compare exact same donor true-terminal suffix and compute/wall-matched ordinary direct32. Feasibility gate passed, but relabel produced14.18M successful terminal proposals vs7.51M true-suffix and learned pseudo targets while catastrophically reducing real native execution. Ordinary direct32 gives54/64 n16 L64,30/64 n64 L64; both donor arms0. Strong negative: increased reward access alone is not sufficient when new target semantics differ from actual long computation. Stop.
