# Verified revival of failed CNOT algebra trajectories

[H24 registered plan](PLAN.md), [H12 registered follow-up](PLAN_H12.md).
This is a finite abstract mathematical planning experiment. The exact
20,160-state GL(4,2) graph consists of elementary row-XOR operations,
identity terminal goal, no solution or distance information to the
policy or selection mechanism. Train 56 roots (8 per distance 2–8),
evaluate exact finite-horizon success on all 20,091 nontrain roots
of depth >=2, including six depth9 roots. The same small MLP and
terminal-only per-time group-relative REINFORCE/Adam run 600 common
ordinary updates, 600 intervention updates and 300 ordinary
specialization updates. All arms padded continuation budgets match.
The bank contains only failed ordinary-root trajectory snapshots,
one randomly selected positive depth per failure, at most 16 distinct
snapshot states per root/depth via approximate reservoir eviction
(repeated re-entry after eviction can be counted as fresh candidate).
No successful source trajectory or held-out root is eligible, but
test states can naturally occur as intermediate states.

## Results (exact held-out root probability %, four paired seeds)

| H24 | Common | Before specialization | Final | depth >=7 | depth >=8 |
|---|---:|---:|---:|---:|---:|
| ordinary |98.24|97.39|97.97|95.95|94.03|
| uniform suffix |98.24|99.73|99.64|99.17|98.65|
| mixed suffix |98.24|99.64|99.64|99.09|98.28|
| mixed full |98.24|86.38|99.39|98.67|97.90|
| policy drift |98.24|99.72|99.67|99.15|98.41|

All four revival conditions beat ordinary on all four seeds, but the
task is nearly saturated and adaptive/full advantages aren't reliable.
The H12 follow-up asks whether the result survives a genuinely
restrictive action budget near exact max shortest distance 9.

| H12 | Common | Before specialization | Final | depth >=7 | depth >=8 |
|---|---:|---:|---:|---:|---:|---:|
| ordinary |76.82|77.50|77.43|61.01|50.07|
| uniform suffix |76.82|90.25|90.86|82.29|72.81|
| uniform full |76.82|82.06|**94.61**|**87.33**|**80.00**|
| mixed suffix |76.82|90.13|90.58|83.10|75.30|
| mixed full |76.82|77.53|93.20|84.36|75.72|
| policy drift |76.82|88.75|89.99|81.54|74.01|

Uniform full-prefix credit followed by ordinary specialization is the
strongest method. All seeds improve over ordinary and uniform
suffix-only:

| Seed | Ordinary | Uniform suffix | Uniform full |
|---|---:|---:|---:|
|42|72.37|89.18|94.36|
|43|77.52|86.85|94.00|
|44|78.52|93.20|95.61|
|45|81.30|94.21|94.46|

The full-prefix mechanism temporarily reduces performance at the
intervention checkpoint relative to suffix-only, but subsequently
specializes more successfully. It is a positive off-policy credit
term for only actual, independently verified completions and norm
matched to the ordinary suffix gradient. It is not unbiased on-policy
policy gradient. No artificial reward, changed goal, or oracle
provided. This corroborates AC's access-and-execution distinction,
though here we have not identified a particular gateway. The effect
does not require adaptive selection (mixed full worse than uniform
full in all four overall seed means). All methods retain near-ceiling
training root competence; gains are on held-out root representations
in the same finite linear group, not independently generated families.

## Selection diagnostic (H12, per-seed means)

| Arm | Fresh suffix hits / 76800 | Mixed groups / 2400 | Unique selected keys | Unique repaired keys | Zero-hit then later-hit same key | Mean age (updates) |
|---|---:|---:|---:|---:|---:|---:|
|uniform|36262.5|401.0|2096.75|1089.25|4.0|849.04|
|uniform full|31554.0|1029.25|2106.75|1204.0|9.25|811.01|
|mixed|37888.0|434.25|2204.0|1165.5|1.25|848.95|
|mixed full|31851.5|1196.0|1943.75|1063.75|1.5|802.92|
|drift|40458.0|316.5|1415.0|767.25|10.0|842.88|

An archive key (root, depth, state) may represent a different
historical prefix after eviction; chronology therefore establishes
that the same native snapshot key had an all-fail fresh branch
group and subsequently a positive one, not necessarily an identical
historical action sequence. Every archived source prefix replay itself
is verified and representative successful full paths are saved in H12.
All successful trajectories in training are independently verified,
not merely representative examples.

The adaptive posterior target slightly increases mixed groups in
suffix-only comparison and yields more unique repaired keys.
Policy drift gives highest raw repair yield and more repeated
zero→success transitions but much narrower selection and weakest
final branching policy. Full prefix credit substantially increases
mixed groups partly because it damages the policy during the
intervention; mixed-signal yield is not enough to predict learning.
At H24, uniform mixed-group rate declines from26.9% to12.3%;
mixed from27.8% to14.2%, while mixed-full rises61.2% to76.7% as
its root execution worsens. Full credit shouldn't be interpreted
as a way of maximizing raw reward variance.

H12 offline exact distance analysis: mean branch groups with
insufficient remaining horizon for any completion were
879.25 uniform, 858.75 uniform-full, 842.5 mixed, 786.75 mixed-full,
813 drift, out of 2400. All these groups had zero actual successes.
This diagnoses a natural barrier of failed-point sampling but the
oracle was never consulted during training. More complete selectors
may learn useful feasibility from prior fresh rollout outcomes,
but no method can assume every archived failed state is recoverable.

## Compute, verification and provenance

Jobs 2978530 and 2978548, both def-zhijing debug, nodes tri0048 and
tri0027, 192 allocated CPU cores, 30s and 29s, exit0. Four workers
(train five/six arms in sequence after each common fork). All explicit
source and five remote result hashes per job verified. The H24
continuation budget is 5,529,600 padded slots per seed/arm; H12
2,764,800. All successful rollout full paths were checked by independent
bit-vector truth-table elementary replay. Offline all241,920 graph
edges independently checked, saved final weights' exact recurrence
reproduced locally, H12 all representative source prefixes and winning
suffix certificates replayed. H12 source age and historical scores
were archived per group; H24 aggregate counts only, no claim of
recovering its exact historical state selection.

See [scheduler H24](scheduler_evidence.txt), [scheduler H12](scheduler_evidence_h12.txt),
[raw result hashes H24](results.sha256), [raw H12](results_h12.sha256).
The raw JSON result records are losslessly archived as deterministic
gzip files (raw also present locally and remote under unique job
directories in scheduler notes). [Compressed SHA](compressed.sha256).
The summary scripts accept either uncompressed or compressed records.
Summaries in [H24](results/summary.json) and [H12](results_h12/summary.json).
No more runs planned; the tighter budget answered the ceiling ambiguity.
