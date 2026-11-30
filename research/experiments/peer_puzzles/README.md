# Complementary successful-state exposure: three puzzle environments

[Registered plan](PLAN.md). All comparisons use ordinary native terminal
success, without path labels, oracle distance inputs or shaped rewards. This
is a terminal REINFORCE small-model diagnostic, not a benchmark PPO/LLM
replication. Three distinct environments share one generic training algorithm:
2x3 sliding tile, four-disk Hanoi, and two-box Sokoban on a fixed map.
All learning runs start from independently learned common ordinary checkpoints
(four seeds), with 600 common updates and 900 continuation updates. Fixed
specialization schedule is 600 exposure then 300 ordinary updates.
Peer and own snapshots are both successful trajectories' uniformly selected
intermediate states, root/depth/count matched; only provenance differs.
Source count 128 rollouts per training root, collected once per policy, and
charged to the padded proposal budget. Ordinary comparator gets corresponding
additional root-only updates. Snapshot banks remain fixed after collection.
All evaluation is unassisted, exact finite-horizon Markov success recurrence
over all held-out starting states, not sampled successes. Held-out roots may
occur as intermediate states during learning, not genuinely disjoint maps.

## Exact results (% probability, macro-average roots and four seeds)

| Domain / metric | Common | Ordinary extra | Own persistent | Peer persistent | Own switch | Peer switch |
|---|---:|---:|---:|---:|---:|---:|
| Sliding, all |24.30|25.45|25.74|28.93|23.97|27.69|
| Sliding, deeper |11.96|13.62|13.03|16.20|11.32|15.00|
| Hanoi, all |19.32|18.70|18.77|18.35|18.91|18.35|
| Hanoi, deeper |1.66|1.40|1.36|0.92|1.60|0.92|
| Sokoban, all |65.74|66.14|65.58|65.62|65.70|67.18|
| Sokoban, deeper |54.67|55.12|55.63|53.29|56.13|55.35|

Training-root competence common: sliding 98.21%, Hanoi 99.99%, Sokoban
99.98%. Thus all qualify as competent with heldout headroom. However,
Hanoi's deep starts are at a near floor. Easier same-depth heldout starts
sliding improve 71.30% ordinary to 78.25% peer persistent; Sokoban 96.68%
ordinary to 99.96% peer-switch, ceiling. Hanoi same-depth near ceiling
all arms. Accordingly, marginal overall Sokoban improvement may reflect
near-start retention instead of learning difficult new planning skills.

Per-seed all-held-out success (%):

| Domain | Method | 42 |43 |44 |45 |
|---|---|---:|---:|---:|---:|
| Sliding | ordinary extra |21.78|32.09|19.63|28.31|
| Sliding | own |23.80|29.88|20.20|29.09|
| Sliding | peer |26.88|33.98|25.64|29.23|
| Sliding | own switch |18.95|28.74|20.98|27.23|
| Sliding | peer switch |25.60|31.05|24.44|29.69|
| Hanoi | ordinary extra |21.48|16.95|18.53|17.85|
| Hanoi | own |21.34|16.93|18.46|18.35|
| Hanoi | peer |19.48|16.92|18.53|18.48|
| Hanoi | own switch |22.12|16.93|18.81|17.79|
| Hanoi | peer switch |19.50|16.92|18.48|18.48|
| Sokoban | ordinary extra |67.44|65.93|66.22|64.96|
| Sokoban | own |64.96|66.93|65.40|65.02|
| Sokoban | peer |66.91|63.91|65.25|66.43|
| Sokoban | own switch |65.22|67.76|64.80|65.04|
| Sokoban | peer switch |68.46|67.28|66.64|66.33|

Persistent sliding peer beats ordinary and own in all four seeds. The
same is true on deeper roots relative to ordinary: ordinary seeds
10.91/19.16/8.06/16.34% vs peer 13.37/21.26/13.37/16.79%.
Specialization is *not* universally additive: sliding peer persistent
28.93% exceeds fixed switch 27.69%. Peer switch improves own switch 4/4
but ordinary 3/4.
Sokoban peer-switch beats ordinary in all four seeds; deeper roots
3/4 but mean improvement only +0.23 percentage point. Persistent peer
does not outperform ordinary. Hanoi essentially negative.

## Provenance and compute

Trillium compute allocation 2978508, def-zhijing, tri0115, one 192-core
node, 12 seconds exit 0. Explicit source hashes and all six results hashes
verified. Initial bank has 28 sliding roots, 12 Hanoi roots (one removed
from proposed 13 roots so source padded budget fits exactly integral
updates; excluded from evaluation), 16 Sokoban roots. Evaluation
307/65/83 roots respectively. Padded continuation+source budget per
seed/arm 7,487,488/5,566,464/9,297,920, equal on all arms within domain.
Actual active moves differ with terminal stopping/residual horizon; exact
counts in records. Training checks every successful native path using an
independent primitive replay implementation. All graph edges independently
checked prior to submission. Archived source bank replay and saved
weights exact recurrence rechecked locally (cross-platform max error
<1e-5). Source certificates: 14,077 sliding, 6,144 Hanoi, 8,189 Sokoban
(28,410 total). Own/peer matched restoration counts verified for both
persistent and switch arms at each root/depth; no evaluation root used
as bank source. Outputs include full compact source bank and paths,
final policy weights, checkpoint score vectors, counters and exact values.
No new training planned solely to polish results.

The strongest cross-domain result is modest but consistent sliding
improvement under peer sharing; peers are useful in Sokoban after
specialization only, while Hanoi demonstrates a clear floor/failure.
These results support complementary experience as a testable mechanism
rather than a universal improved RL algorithm.
