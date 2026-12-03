# Interleaved legitimate row/column synthesis does not beat simpler portfolio

[Registered plan](PLAN.md), [fixed policy results](summary.json), [raw trajectories](raw.json.gz), [source-style 40-action MCTS](mcts_summary.json), [MCTS raw verified circuits](mcts_raw.json.gz). Exact same original all-to-all CNOT artifact goal, every gate charged; model sees M for left operations and M^T for right. Store left/right gate sequences; native reduction = chronological left followed by reversed right. Independent full truth-table verification of every success; no oracle during action selection. Same100 official Gold and independent128 actual-source25-move random-walk states excluding all Gold algebraic forms; no training. Classical bidirectional elimination is old ([AECM/MGC](https://arxiv.org/abs/1407.0070)), so this is a causal question rather than new method.

Fixed greedy learned side selection, mixed value-based92/100 exact Gold compared with best row/column92; fresh116/128 vs118. Informed cross-value89 vs85 Gold,111 vs110 fresh. Random per-step side choices best16 gives96/121 mixed,90/119 informed, weaker than ordinary coordinate portfolio at comparable logical calls. All fixed trajectories solve. Thus some useful dynamic interleaving, no strong general advantage.

Source-style Gumbel MCTS expanded from20 to40 action space (row and column), current unshaped mixed reward, same source discount/qtransform, each side normalized prior, averaged value. 50 sims in hybrid has two network head-pair calls per underlying node; compare to source row100 and two separate source50 runs, select smallest valid artifact.

| Method | Gold exact opt /100 | Fresh exact opt /128 | Active nominal head-pair calls |
|---|---:|---:|---:|
| row50 |84|115|92922|
| col50 |85|108|93075|
| row100 |86|119|183315|
| hybrid50 |88|111|185640|
| separate row50+col50 |**94**|**122**|185997|

All228 solved in each arm. Exact fresh result independent of Gold, no selection using distances during search. Hybrid changes prior calibration/action space, so not an exact identical-algorithm comparison; nominal calls include roots and every simulation, actual batched padding separately recorded. Both policy/value computed for each head pair. Learned two-sided environment not superior to simply running existing solver in two orientations. **CUT as primary intervention**, no new training.
