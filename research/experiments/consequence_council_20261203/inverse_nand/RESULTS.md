# Inverting the certified NAND evaluator: negative consequence

All 80 eligible EPFL4 cut truth tables had AIG witnesses independently translated and verified to fit <=16 NAND gates. Selection depends only on feasibility, not learned outcomes. Witnesses not fed to optimizers. 640 independent restarts ×600 candidate steps =384,000 exhaustive 16-assignment candidate checks per arm (6,144,000 truth bits). All arms share paired initial hard topologies; learned and algebraic gradient arms share Gumbel draws. Every learned and algebraic forward bit exactly matched independent discrete evaluator throughout the run, so differences are search gradients, not approximation artifacts. The model's frozen actual 22 weights are the historical interval-certified noisy RL NAND executor; 15 leaf ticks and 5 topological gate ticks implement its certified hard semantics, not native synchronous full graph. No learned weight updates.

| Method | Exact target functions /80 | Exact restart traces /640 | Average best Hamming error /16 | Actual wall |
|---|---:|---:|---:|---:|
| Algebraic straight-through NAND |0|0|2.692|76.07s|
| Learned straight-through NAND |0|0|2.302|147.46s|
| Discrete Hamming local search |3|3|2.319|2.89s|
| Glucose4 exact SAT |80|80/80 solver calls|0|14.81s aggregate solver CPU time, 8 workers|

The learned surrogate slightly improves best Hamming error over ordinary gradients but is far weaker than actual discrete synthesis. All three local search circuits and all SAT circuits checked independently as integer bit tables. SAT has one call per target, no equal candidate-count assertion. The learned derivative objective remains differentiable and exact on its forward pass, but no evidence of useful inverse-design consequence. At update599, average currently sampled error was 6.234 (learned) vs4.786 (plain); the lower best-ever learned error does not imply stable optimization. **Cull**, no EPFL8 or further tuning.

GPU submission rejected by scheduler user QoS limit; CPU debug submission rejected because another job occupied partition. Neither allocated resources. Local Python torch2.7.0 CPU run, unchanged settings. Two-target smoke verified forward equivalence before full run. Remote staged immutable source manifests in source.sha256/cpu_source.sha256 correspond to original plan versions before scheduler notes appended; source files unchanged. See PLAN.md for direct differentiable-logic prior art; no method novelty claim.
