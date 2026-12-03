# Does disagreement between equivalent circuit encodings tell a solver when to depart?

On 512 held-out four-wire reversible-circuit synthesis problems, one stepwise vote across eight equivalent wire labelings found 351 provably shortest circuits. Keeping eight independent proposals alive, one per labeling, found 431. Calibration on 2,048 separate roots using only verified lengths chose to vote at every disagreement. The learned rule therefore recovered ordinary ensemble voting. Cull as a competitive departure policy.

| Deployment | Optima / 512 | Solves / 512 | Mean capped length | Actual policy queries |
|---|---:|---:|---:|---:|
| Native greedy | 293 | 505 | 6.441 | 3,291 |
| Calibrated departure / unconditional vote | 351 | 512 | 6.074 | 24,880 |
| Best verified of eight complete labelings | 431 | 512 | 5.846 | 26,279 |
| Native width-eight beam | 421 | 512 | 5.875 | 20,480 |

Every multi-query arm had the same upper bound of eight four-loop queries per round for 16 rounds. The beam also uses transition enumeration, terminal checks and candidate sorting. Failures count as length 17. Query totals measure logical calls using cached logits. Each arm used identical root matrices. The frozen policy previously excluded these roots from reset sampling, but they can occur as intermediate states. The calibration and held-out reset lists are disjoint. Exact distances were opened only after rollouts. The final circuits replay under an independent packed row-XOR routine, which also checked every stored state-action transition.

At root 7295, native repeatedly applied gate 9, its own inverse, for all 16 steps. All three eight-query methods instead found the six-gate optimum. Root 6711 was the sole case in which voting returned a shorter circuit than keeping complete frames alive. Voting found the exact seven-gate path 2,8,11,6,0,4,8 where the best fixed-frame run used eight. The native beam independently recovered the identical path. Conversely, voting lengthened 100 solutions against the fixed-frame portfolio. At root 12795, its first move changed a native seven-gate optimum into an eight-gate route. Compared with native greedy, voting shortened 109 routes and lengthened 25.

This is an inference experiment on the project's own archived terminal-reward-trained four-loop transformer, with finite classical optimality verification. The original model's training and group-normalization caveat are documented in the [frozen policy report](../alphacnot_deep_20261203/looped_access/RESULTS.md). Calibration candidate selection used 2,048 rollout roots per threshold. No new GPU time. Finite GL4 permits a complete 20,160-state classical distance table.

[Registered plan](PLAN.md) · [Reproduction script](run.py) · [Calibration roots, archive SHA-256 and totals](summary.json) · [All held-out paths and query counts](rollouts.jsonl.gz). From this directory run `python3 run.py` with NumPy. Source checkout bcfa650a, local CPU, Python/NumPy float64 probability normalization, fixed RNG seeds 17311 and 17312.
