# Native terminal-RL acquisition under noise — negative

Job 3000396, def-zhijing/compute, one 192-core node tri0135, completed
37s, exit 0. All six prescribed runs completed. Compared to the exact
same initial weights and compute of the archived ordinary RL prefix
(three seeds), both whole-training and delayed noise fail to reach
the native qualification criterion. No intermediate labels were used.

| Training | 1 hop | 2 hops | 3 hops | 4 hops | Qualified | Mixed groups |
|---|---:|---:|---:|---:|---:|---:|
| Ordinary | 86.72% | 30.99% | 25.65% | 21.48% | 0/3 | 15,181 |
| Noise throughout | 75.78% | 22.92% | 19.66% | 18.62% | 0/3 | 15,283 |
| Noise only after 800 updates | 85.16% | 34.90% | 25.13% | 21.09% | 0/3 | 15,692 |
| Ordinary CE benchmark | 100% | 100% | 100% | 99.87% | 3/3 | — |

Mean greedy accuracy on the same 256-case native banks; all seeds
included. Full-noise training is worse, delayed training essentially
matches ordinary except small 2-hop gain. All remain near chance on
long-cycle 11/15-hop tests. Additional successful mixed reward groups
did not yield competent composition. Not a pure reward starvation issue,
and not a universal failure of RL: other search budgets, curricula and
estimators could succeed. Within the matched pilot, adding noise did not
solve native RL acquisition.

Per seed exact native counts /256:

| Seed | Ordinary | Noise throughout | Delayed noise |
|---|---|---|---|
|42|230,138,84,55|199,75,44,48|235,96,58,54|
|43|229,61,57,53|223,65,59,53|221,132,89,57|
|44|207,39,56,57|160,36,48,42|198,40,46,51|

[Independent audit](audit_acquisition.py) verifies all six same initial
hash, data/action/noise streams, 2000 updates, 384,000 proposals,
node and attention-pair ticks against ordinary baseline. NumPy replay
of 48 evaluation panels had exact counts with maximum expected
probability difference 2.68e-7. All retrieved checkpoint and JSON
checksums matched. [Scheduler evidence](scheduler_evidence.txt),
[replayed audit](audit.json), [manifest](results.sha256). The compact
archive includes retrieved checkpoints, JSON and per-run logs;
[archive digest](archive.sha256). Remote raw results at
`/scratch/memoozd/rrl/ut-pointer-acquisition-20261202/results/`.

Interpretation: the primary partial extrapolation improvement arose
from a model already competent via terminal-label CE. It does not
establish noise can teach a looped attention model to route memory
directly from terminal RL. The small pilot's next direction should
focus on acquisition mechanism rather than more long-loop tests on
incompetent policies.
