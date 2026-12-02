# Compression controls and native-only execution controller

Job3003510 completed exit0,35s on Trillium CPU, def-zhijing. Six equal-budget hard/independent-branch training pairs (600 aggregate updates each condition, 4×150 independent; both use exactly same example/update streams), 48 frozen-backbone terminal-RL scheduler endpoints (24 sources × global/dynamic). 240 independent NumPy evaluation panels matched all integer exact/path/action-choice counts; maximum expected probability error8.93e-6. Source/final parameter digests, paired task/action hashes, query and attention-pair ticks verified. Raw endpoint/results/weights archived.

## A. Generic averaging controls (fresh split2 banks)

Mean exact greedy on 15-hop / every 15 outputs correct (%, 3 paired seeds). All input tables/labels same and fresh. Frozen competent CE base, hard-tie600, same-budget four separately trained tied branches, temporal averaging of four ordinary hard checkpoints at150/300/450/600, collapsing earlier free periodic phase blocks, and matrix-only averaging (bias/norm vectors from block0), vector-only converse. No OOD selection. All inference variants except default periodic have 10,224 parameters; same one-block call per tick.

| Variant | CE final | CE all15 | RL final | RL all15 |
|---|---:|---:|---:|---:|
| Frozen CE |30.34|27.28|30.34|27.28|
| Hard final |18.82|14.45|24.09|18.95|
| Independent branches mean |37.24|34.90|44.86|42.19|
| Temporal mean4 |27.41|24.02|53.45|51.63|
| Free phase default |30.21|26.82|17.12|10.42|
| All-phase weight mean |35.55|32.62|47.14|43.95|
| Last phase only |35.35|31.97|43.55|40.76|
| Phase matrices averaged only |49.41|46.29|57.88|54.82|
| Phase vectors averaged only |29.04|25.59|12.24|5.86|

The simple temporal and independently branched weight averages demonstrate that training phase-specialized blocks is not necessary. Matrix-only effect is a registered ablation, not a tuned default. Its stronger observed outcome suggests learned matrix transformations are more important here than averaging layer-norm and bias vectors, but no unique causal mechanism established. All four omitted-block variants reported in raw data; no selection. The hard model's exact SHA matches the prior job3003240 hard endpoint; same training stream and physical backend. Model compression is a deterministic inference operation, not a new learned selection mechanism.

## B. Native-only learned scheduler

A separate small controller with access to the current continuous frozen query decides which of four learned blocks to use. Fixed global controller selects one block per rollout; dynamic model selects at every hop. 600 matched native-only binary terminal-reward updates; backbone parameter hash remains unchanged. Evaluation greedy, no extra proposals, same per-hop block-call count. Mean of 12 sources per source objective (9 archived plus 3 new fixed cyclic). All native and OOD labels and clean inference unchanged.

| Source objective | Controller | Native4 | 15-hop | Default | Native-selected single | Weight mean |
|---|---|---:|---:|---:|---:|---:|
|CE|global|99.93|33.37|31.46|33.40|34.16|
|CE|dynamic|99.87|34.18|31.46|33.40|34.16|
|RL|global|99.43|30.97|16.37|31.14|39.71|
|RL|dynamic|99.43|28.06|16.37|31.14|39.71|

Terminal-only training can choose a better schedule than the normal periodic model, but does not exceed the simple native-selected single block or deterministic mean compression in RL. Dynamic flexibility does not improve beyond static selection. Mixed-group counts across 12 RL-source controllers about6015 global and6136 dynamic, so not simply zero reward gradient; native success is almost saturated and may not identify deep reusable capabilities. No claim impossible to learn a better scheduler under a different setup. No oracle-selected schedule deployed.

Follow-up registered to discriminate averaging from restoration of an earlier checkpoint, and transfer to earlier NAND/nonlinear tasks. This is closely related to established [Stochastic Weight Averaging](https://arxiv.org/abs/1803.05407) and [model soups](https://arxiv.org/abs/2203.05482); averaging itself is not novel. Specific recurrent computation and terminal-RL observations are the empirical finding, not a priority claim.
