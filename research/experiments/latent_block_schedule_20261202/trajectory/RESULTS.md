# Temporal averaging creates better measured computation than captured checkpoints — conditional result

Job3003576 completed exit0,46s; exact replay of six pointer hard-tie600 CE/RL continuations and twelve historical named-domain ordinary terminal-RL trajectories. No new SGD objective or added supervision. Snapshots captured retrospectively by deterministic replay; source/final and four-snapshot average digests matched exact previous records. Archived ordinary/noisy weights reused for named comparator, full prefix and ordinary suffix reconstructed exactly. Independent NumPy pointer replay 228 panels with zero count mismatches (max expected probability difference1.61e-5); 36 named variant evaluations re-run on local backend, all integer scores exact (max probability difference5.96e-8). Named generator checks symbolic scalar oracle for training/test tasks. Named cross-host re-evaluation uses existing source rather than independently written forward. Input/result source manifests verified. Fresh split3 and fresh named seed740333.

## Pointer task: temporal average versus every individually captured checkpoint

Snapshots every50 updates from0 to600 inclusive (13 individual states). Mean12 averages equally every50 positive checkpoint; mean4 every150; trailing is450,500,550,600. No held-out labels in averaging or native checkpoint selection. Every 15-hop test is a nonwrapping single cycle, with distinct true targets, 512 cases per seed shared across variants. Secondary oracle best individual is descriptive only, never deployed. Exact final counts:

| Objective | Seed | Frozen t0 | Ordinary t600 | Best individual captured (any t) | Native-selected snapshot | Mean4 | Mean12 | Trailing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|CE|42|73|113|143|73|126|132|125|
|CE|43|55|124|124|50|73|57|120|
|CE|44|335|33|335|335|197|219|205|
|RL|42|73|24|207|73|179|224|145|
|RL|43|55|128|179|40|174|184|304|
|RL|44|335|199|335|335|455|444|407|

All three terminal-RL mean12 endpoints beat their best captured individual state. Fixed rule, no checkpoint or weight selection on OOD. Finite sampling every50 does not preclude an uncaptured superior point. Mean12 is not simply reverting to the initial competent model in these three seeds. CE does not show mean12 superiority.

| RL variant | Exact15 | Entire path15 | Changed-answer pair both |
|---|---:|---:|---:|
|Frozen original|30.14|26.69|64.10|
|Final ordinary|22.85|17.51|32.09|
|Native-selected snapshot|29.17|—|—|
|OOD-oracle best captured snapshot|46.94|—|—|
|Mean4|52.60|50.52|82.01|
|Mean12|**55.47**|**54.04**|**86.12**|
|Trailing|55.73|52.80|74.08|
|Source/final interpolation .5|53.19|51.69|80.91|

Averaging can assemble a more effective recurrent computation than any of the archived snapshots, without additional inference block calls, parameters or oracle labels. This is exact long-horizon execution on supplied lookup tables; not long-horizon planning or discovery of a logarithmic-depth algorithm. The architecture gives requested number of hops. Three qualified source checkpoints only. Averaging is an established method; no claim of novelty in SWA, interpolation or model soups.

## Frozen extension to previously untrained non-bijective functions

See preregistered OOD_FUNCTIONS_PLAN, independent NumPy evaluation `ood_functions.py`. Same 16-key input fields, training only on permutations. Uniform arbitrary functions and random simple 10–15-hop tails into fixed points, random ordering and labels. 512 cases/family; changed first successor counterfactual restricted to changed 11-hop answer. Exact path to first fixed point avoids claiming stable terminal coincidence is computation.

| RL variant | Arbitrary function 11-hop exact | Every first11 | Tail11 exact | Whole path to fixed point | Changed-path pair both |
|---|---:|---:|---:|---:|---:|
|Frozen original|82.16|79.36|77.99|56.38|68.00|
|Final ordinary|66.15|57.36|51.89|34.18|40.78|
|Mean12|**93.16**|**91.80**|**91.73**|**77.73**|**88.12**|

This demonstrates new structural transfer in addition to merely longer permutation paths. It is not beyond the 16-ID interface or arbitrary program execution. Fixed points can inflate late target-only success, so all-path metrics are primary. All six source trajectories and five prespecified variants retained in raw output.

## Boundary: does ordinary temporal averaging explain earlier noise gains?

Named-domain mean expected exact root accuracy on fresh 256-leaf irregular trees, three original seeds. No intermediate labels. Historical width2 NAND and width16 others. Captured ordinary suffix snapshots at300/600/900/1200 after exact ordinary1800 update prefix; mean4 equal arithmetic average. Archived Gaussian perturbation during matched suffix, clean inference. The target all-node graph metric also checked on fresh 32-node DAGs.

| Domain | Frozen prefix | Ordinary final | Ordinary mean4 | Noisy final |
|---|---:|---:|---:|---:|
| NAND |81.20|80.53|80.67|**99.97**|
| RPS |72.93|78.92|74.47|**96.48**|
| Minimax |38.03|44.84|42.71|**98.95**|
| Mixed MIN/RPS |48.75|48.67|50.84|**79.29**|

All-node DAG success (greedy all internal gates): NAND ordinary final58.33%, mean4 58.85%, noise100%; minimax final/mean0%, noise50%; RPS final16.67%, mean4 19.79%, noise61.98%; mixed final/mean0%, noise8.85%. Thus temporal averaging cannot reproduce the principal prior noise gains under this simple same-budget rule; it appears to solve a distinct issue in pointer execution. Do not infer equivalence of the mechanisms. Captured snapshots, means, interpolation and noisy reference all retained. No new training or tuning of noise.

## Decision

The strongest new result is not randomized execution phase (negative), or training a scheduler (partial only). It is the preference of ordinary terminal RL for weight trajectories containing collectively more reusable computations than the endpoint exhibits. Generic averaging works unusually well here and independent blocks are not required. It does not universally replace noise. Future tests could explore whether an online averaged policy can generate stronger terminal-reward data, but require a new concrete hypothesis and matched compute rather than indiscriminate scale-up. No additional jobs launched.
