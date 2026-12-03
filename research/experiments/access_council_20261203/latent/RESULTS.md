# Native associative execution-order exposure

## Motivation and design

Previous latent experiments showed raw query vs raw value failures even when both operands previously decoded correctly, and relabeling a model's incorrect visible intermediate increased reward access but destroyed original goal competence. Here all task goals remain untouched: an associative, noncommutative composition of independently drawn arbitrary functions may legally execute under many binary bracketings. A learned 44,096-parameter binary operator receives opaque native operands, no intermediate readout, answer, reward, consistency regularizer, reset, or oracle selection. External legal schedule supplied, so no autonomous scheduling claim. Compare same exact task/label stream, same 7 merge calls, same terminal sampled reward, and same initialization across left, balanced and randomly bracketed L8 training; longer direct L32 control matched block/backprop count. Strong explicit own decoded carry always included; exact classical array evaluator cheaper. See PLAN for predeclared joint balanced+two random n64 L64 gate.

Direct prior art: [Ong & Veličković](https://proceedings.mlr.press/v198/ong22a.html) learn latent commutative monoids via structural/associativity regularization to support O(log n) depth; [Recursion in Recursion](https://proceedings.nips.cc/paper_files/paper/2023/hash/db178cd03313e23cffb8937e93f0d464-Abstract-Conference.html) uses balanced recursive architecture for length generalization. Generic tree reduction/associative computation and architectural bracketing are not novel. This test concerns unchanged-terminal-reward exposure to actual legal schedules with noncommutative arbitrary function maps.

## Frozen evidence of inaccessible alternate computations

Prior strong direct32 model from previous wave. At n64 L64, left sequential native used63 dependent block calls and solved31/64 changed-program pairs. Balanced uses six dependent block calls, random tree depth9/12, right63; all solved0/64. Own discrete carry solves all64 under balanced/random. Thus same input/target can be accessible under one legitimate computation schedule and inaccessible under another.

Frozen role audit, 16-map subset of same task bank; compare first local failures where both child outputs already exact (not conditioning on model for training or selecting evaluation). Total failure events over internal merge nodes, and repairs by fresh re-encoding either child from its own exact readout:

| schedule | local failures | query fresh only | value fresh only | both fresh |
|---|---:|---:|---:|---:|
|Left|7|7|0|7|
|Balanced|83|50|59|83|
|Right|16|0|16|16|
|Random tree1|82|43|59|82|
|Random tree2|74|29|61|74|

At each schedule's first failure node, all16 head3 actual query address maps remain exact; nevertheless output readout fails. Left first failure6+1, right1+2, balanced2+2. Left errors repaired by refreshing stale query; right errors repaired by refreshing computed value; mixed schedule admits both. This is genuine asymmetric local failure caused by native operand representation, not only incorrect preceding readout. Diagnostic CPU replay separately executed one merge at a time, not bitwise GPU panel. Full per-node intervals, actual predictions/heads, role-rescue arrays, witnesses and labels under audit_frozen.

## H100 results — genuine access improvement, failed ambitious gate

Same initial checkpoint for all branches; same L8 tasks/actions (index-based uniform draws), same final exact reward. L8 arms each 65,536,000 terminal proposals and896,000 block merges/backprop; direct32 control14,778,368 terminal proposals and894,784 block merges/backprop. Direct32 has more target-depth per sample but fewer terminal groups, exactly the planned block-work control. Every training batch uses independently sampled key universes per instance, avoiding prior shared-key-set confound.

| schedule in training | successes | mixed reward groups | actual training sec |
|---|---:|---:|---:|
|Left L8|65,526,563|762|20.74|
|Balanced L8|65,529,897|2,275|12.38|
|Random L8|65,518,708|3,435|15.62|
|Direct left L32|14,714,263|1,776|16.64|

The random arm accesses 4.5× more informative mixed groups than ordinary left at same terminal proposal/compute count despite slightly fewer successes. All L8 training essentially mastered the objective; no claim of initial zero gradients. Random bracket depths3/4/5/6/7 occurred28/888/836/231/17 updates, respectively. Schedule variation expands exposure to role/age combinations, not mere longer sequence length.

### Primary metric — same true program correct for all three alternate schedules
Both the original program and changed-last-primitive counterpart must be correct under balanced and two independent random bracket schedules. 64 independently keyed task pairs in each panel.

| n,L | frozen direct32 | ordinary left8 | balanced8 | random8 | continued direct32 |
|---|---:|---:|---:|---:|---:|
|16,8|57|54|64|64|38|
|16,16|4|1|53|61|0|
|16,32|0|0|9|38|0|
|16,64|0|0|0|2|0|
|64,8|1|4|62|64|0|
|64,16|0|0|12|39|0|
|64,32|0|0|0|0|0|
|64,64|0|0|0|0|0|

All 64 denominators, exact whole 16/64-row functions each. Random intervention materially improves native legal execution-order generalization despite same reward, equal number of blocks, same L8 input tasks. E.g. n64 L16 39/64 vs balanced-only12 and ordinary0; n16 L32 38/64 vs balanced9. It fails registered primary n64 L64 gate (needs52/64; got0), so conditional n1024/n256/non-permutation panels not launched.

### Raw schedule-specific endpoints

Random8 model changed-pair exact at n64 L16: left62/64, balanced55, right0, random59/48. At n16 L32: left61, balanced55, right0, random56/46. At n64 L32: left48, balanced13, right0, random25/1. Right-heavy extrapolation remains a hard barrier. Strong own-discrete swap carry is exact64/64 at all tested lengths and widths; no native universal guarantee. Continued direct32 actually worsens native width64 performance (n64 L64 left6/64 vs frozen31), plausibly difficult longer-target update quantification but no mechanism established.

On random8 n64 L16, native balanced55/64 (both original and changed correct), four dependent block calls and observed paired full panel inference0.0254s vs left62/64,15 depth,0.0739s; explicit balanced swap64/64 and0.1089s. n16 L32 balanced55/64,5 depth,0.0312s vs left61/64,31 depth,0.1430s and swap64/64,0.1256s. These timings are diagnostic GPU-host wall with batched ready nodes, not guaranteed hardware speedup at equal exact accuracy. Classical array evaluator much cheaper. The consequential performance endpoint remains unmet.

### Raw post-training first local failures

Replay same 16-map n64 L64 subset and legitimate schedules, audit each merge whose two child own readouts were already fully correct but native result wrong. Random moves first such failure to larger operand sizes: balanced2+2 before →4+4 after fixed balanced training →8+8 after random training; random tree1 2+2→3+2→8+6; tree2 1+2→3+3→6+16. These are observed first failures in topological order, not certified depth thresholds.

| schedule | local fail events frozen | after balanced8 | after random8 |
|---|---:|---:|---:|
|Balanced|83|32|26|
|Random tree1|82|33|23|
|Random tree2|74|35|22|
|Left|7|17|21|
|Right|16|16|16|

All first-failure head3 queries remain entirely correct except balanced-trained left first15/16; fresh re-encoding both operands repairs all local failures on eligible examples, role-selective repairs preserved. Random exposure improves left/right constituent role reuse out to larger contiguous subprograms but long chains fail globally. Note total local-failure counts are conditional on correct children and depend on their survival; do not interpret reduced counts alone as universal local error rates. Actual endpoint/joint scores support improvement.

### Disposition

**Keep the causal result; no breakthrough.** Ordinary terminal reward on mathematically equivalent legal schedules can access latent computational behavior inaccessible to learning exclusively from one schedule. The method substantially improves mixed-depth reuse at meaningful smaller widths but cannot yet produce exact universal native parallel execution at the desired larger scale. Strong classical and explicit-discrete controls win, and prior art on learned associative operators/tree recursion is substantial. Randomization affects both dependency depth and child-role distribution, not isolated randomness alone; comparison with fixed balanced and deepest left controls is informative but not a proof of which property matters. No further training or scale in this wave.

Slurm1479514 H100 def-zhijing/debug completed2m12 exit0, no active allocations. Source stage + local hashes match. All labels and schedule legitimacy independently scalar-checked, same input/target sampled L8 updates byte-identical across arms; raw stage truth labels rechecked. See SHA256SUMS and source, actual weights/logs/traces, and complete eval JSON/NPZs. Single fixed discovery seed; no confidence interval or novelty claim.

### Parent-requested bounded schedule-complementarity gate (post hoc diagnostic)
Predeclared gate in PORTFOLIO_PLAN: ≥10/64 extra exact changed pairs beyond best left/balanced single at n64 L32 to justify a learned chooser. Existing untouched raw predictions suffice; no new computation or training. Union gains across n16 L16/L32, n64 L16/L32 are respectively0/3/2/9. n64 L32 left alone48/64, left+balanced oracle53, left+balanced+first random57, left+two random53. Four roots only first-random schedule solves and four only balanced solves; left uniquely22. At equal 3(L−1) block calls, balanced+left+random oracle better than left+two random. However this is verifier-dependent selection, not deployable chooser, and fails ≥10/64 predeclared gate narrowly. Do not launch chooser or scale. Complementarity exists but limited at 3× work. All raw overlaps in portfolio_overlap.json and reproducible portfolio.py.
