# Official DNAR with additional Gaussian feature noise

12 full runs, 3 paired seeds per task, 1000 updates, h128, original config and dataset generator. Exact source revision 12f3f0bd0a70568386e43b2d841422f28ed53698. Original Gumbel attention, discrete states and teacher-forced hint supervision unchanged. Only training-time pre-bottleneck continuous feature Gaussian noise .3 added in noise arm. Primary final checkpoint, no validation selection.

| Algorithm | Mode | Test node/pointer accuracy | Exact graph accuracy | Verified independent-set feasibility | Verified maximality | Mean subset fraction |
|---|---|---:|---:|---:|---:|---:|
| bfs | fixed | 100.00% | 100.00% | — | — | — |
| bfs | noise30 | 100.00% | 100.00% | — | — | — |
| mis | fixed | 100.00% | 100.00% | 100.00% | 100.00% | 27.30% |
| mis | noise30 | 100.00% | 100.00% | 100.00% | 100.00% | 27.30% |

## Per-seed final metrics and training compute

| Task | Seed | Mode | Exact graph accuracy | Processor node-steps | Edge-steps | Noise hook calls | Seconds |
|---|---:|---|---:|---:|---:|---:|---:|
| bfs | 40 | fixed | 100.00% | 7668480 | 47905440 | 0 | 387.2 |
| bfs | 40 | noise30 | 100.00% | 7668480 | 47905440 | 15000 | 526.2 |
| bfs | 41 | fixed | 100.00% | 7668480 | 47980650 | 0 | 420.7 |
| bfs | 41 | noise30 | 100.00% | 7668480 | 47980650 | 15000 | 483.1 |
| bfs | 42 | fixed | 100.00% | 7668480 | 47980410 | 0 | 430.4 |
| bfs | 42 | noise30 | 100.00% | 7668480 | 47980410 | 15000 | 504.7 |
| mis | 40 | fixed | 100.00% | 7668480 | 48060630 | 0 | 314.6 |
| mis | 40 | noise30 | 100.00% | 7668480 | 48060630 | 15000 | 449.7 |
| mis | 41 | fixed | 100.00% | 7668480 | 47897460 | 0 | 317.0 |
| mis | 41 | noise30 | 100.00% | 7668480 | 47897460 | 15000 | 408.7 |
| mis | 42 | fixed | 100.00% | 7668480 | 48230400 | 0 | 298.1 |
| mis | 42 | noise30 | 100.00% | 7668480 | 48230400 | 15000 | 461.2 |

Original software uses hard discrete projections and teacher-forced intermediate execution labels: this is not a direct equal-supervision comparator to terminal RL. The extra Gaussian feature noise does not perturb the teacher-forced next-step discrete state. The official MIS routine imitates a randomized *maximal* independent set algorithm, not optimum maximum independent set. The test distribution here is the upstream ER sampler at n64; no claim of extra adversarial topology validation. The checkpoint weights were not serialized by this wrapper; seed, exact source/config, installed dependencies, metrics and logs are preserved for reproducibility. The published training script uses validation checkpoint saving; the prespecified final checkpoint here avoids selection.
