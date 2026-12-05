# ADAM prospective signed-momentum closure — **FAIL (0/5)**

The missing negative-only control changes the interpretation substantially. **Only the expensive/high-LR competent checkpoint reproduces the direction of the original F40 sign split.** Four competent ordinary-LR checkpoints do not. One exhibits almost the opposite: negative-only gains rare competence while preserving substantially more broad competence than positive-only. Do not claim a universal sign-based acquisition/destruction separation.

[Locked plan](PLAN.md) · [raw machine-readable endpoint comparison](summary.json) · [full analysis log](analysis.log). Every new condition used the actual F45 state/history; no extra policy proposals, new training or projection tuning.

## All competent checkpoints

Each cell is percentage-point change in exact shortest-hit probability q: **rare / broad nonanchor**, relative to the corresponding frozen source. Eleven literal zero-current-gradient updates use the historical full, positive or negative first-moment component with the original second moment, Adam time and LR. Matched arms rescale resulting endpoint displacements to native full displacement norm before scoring.

| Actual signed history | Frozen q (rare/broad) % | Full moment | Positive-only | Negative-only | Pos matched L2 | Neg matched L2 |
|---|---:|---:|---:|---:|---:|---:|
| LR1 pre5 | .0012/98.3362 | +.289/−.103 | +.900/−.121 | −.001/−.043 | +.383/−.061 | −.001/−.033 |
| LR1 pre15 | .3921/98.2233 | +.695/−.132 | +.571/−.954 | **+.577/−.009** | +.560/−.864 | **+.634/−.029** |
| LR1 pre25 | 2.6935/97.8335 | +2.597/−.789 | +3.484/−1.257 | −1.497/−.183 | +3.058/−1.150 | −1.594/−.410 |
| LR1 pre35 | 7.6326/96.7820 | +.062/−.677 | +.068/−.827 | −.353/+.166 | +.064/−.775 | −.960/+.173 |
| LR3 pre5 | .8448/97.9404 | +.261/−4.905 | **+3.556/−4.030** | −.831/−23.789 | +.348/−3.085 | −.811/−12.156 |

Preregistered material sign split requires positive +0.5pp rare, negative rare gain at most 25% of positive, negative broad loss >=0.5pp relative to both positive and frozen, in **both** natural and full-displacement-norm-matched arms. Actual-magnitude pass 1/5, norm-matched pass 0/5, joint pass 0/5 (required 4/5). Even with all magnitude thresholds stripped, the directional criterion (positive rare gain >0, negative rare gain less, negative broad loss larger and negative) is 1/5 in both assays. The only natural magnitude pass loses its positive gain at smaller matched norm. Thus result is not a fragile threshold miss.

## The most important root-level findings

- **LR1 pre15: negative-only is productive, not uniformly destructive.** Both sign components newly solve the same rare root 7734 greedily. At matched L2=.0701398, negative acquires +.634pp rare with -.029pp broad loss; positive gains +.560pp with -.864pp broad loss. Negative has five newly greedy nonanchor roots and loses five; positive gains four and loses 28. On the separate archive-unvisited-ID sample, negative loses -.130pp versus positive -1.304pp. This is a direct sign-only counterexample, not merely less motion.
- **LR1 pre25: production and suppression happen, but no universal broad-destruction direction.** Positive newly solves 7706/7993; negative loses 7723/7722. Those rare effects survive full-norm matching. Negative still damages broad less than positive (-.410pp vs -1.150pp at matched norm). Negative simultaneously has 26 newly greedy and 113 lost broad nonanchor roots, versus positive 15 acquired / 217 lost. Which capability is being measured matters.
- **LR1 pre35: negative improves broad q while suppressing the rare branch.** At matched norm, +.173pp broad / -.960pp rare; rare root 7993 lost while 112 broad greedy roots gained and 73 lost. Opposite of the original presumed negative-destruction story on broad competence.
- **LR3 pre5: a repeat of the qualitative F40 phenomenon at high LR.** Positive natural component adds rare roots 7723, 7706, 7722; negative loses 7734 and 4,632 nonanchor greedy roots. Even after normalization to the smaller native full displacement (.2515096 L2), negative remains much more destructive to broad q (-12.156pp vs positive -3.085pp), while positive rare gain drops to +.348pp and gains zero new rare greedy. This reinforces regime dependence, not universality. The selected pre13 F40 witness remains valid.

All 5 competent checkpoints came from just two pre-existing actual signed training paths, sharing initial policy and proposal bank; not independent seeds, and no independent generalization population. Positive/negative components are weighted gradients from the same actual signed history; this intervention does **not** simulate counterfactual all-positive or all-negative training histories. q is exact probability of reaching a shortest solution under unchanged policy, not sampled success fraction or ordinary accuracy. Score differences cannot be added across components; their interaction is nonlinear. Anchor closure exclusions match F45 and do not make disjoint descendant state sets; separate 512-ID sample is only ID-disjoint from archive.

## Audit and decision

All 5 source histories reconstruct exact final arrays; prestate, m, v and final hashes match F45. All 85 compared historical arrays (17 per checkpoint) exactly match F45: full/positive/frozen q and greedy at both step endpoints where relevant, and all seven scoring/root lists. New raw root arrays, condition hashes and full signed moment decomposition retained. Original source input checksum checks and all 20 downloaded result checksums passed. Local [analyze.py](analyze.py) performs parity assertions and fixed gate calculation; no fitted hyperparameter.

Trillium CPU job3024546 completed 61s with 192 allocated CPUs (3.2533 allocated CPU-hours), 5 single-thread workers, peak RSS1,593,252 KiB. Account def-zhijing; exact original scipy-stack/2026a Python3.11.5 / NumPy2.4.2 through uv --no-project pinned original interpreter. Archive source checksums in historical_inputs.sha256, operational scripts source.sha256, output checksums outputs.sha256; remote run /scratch/memoozd/rrl/adam-signed-momentum-closure-20261204. No new proposals, verified samples, trained samples or GPU. Local preflight missing Lean/CUDA cluster requirements is expected for this frozen CNOT experiment.

**Decision: close optimizer-specific geometry/sign separation as a flagship under the requested 4/5 gate.** Do not run another static projection, sign-separated Adam or momentum-extrapolation tweak. F38/F40/F41 remain narrow selected witnesses rather than a common training law. One genuine conceptual correction is that suppression/acquisition are *capability-dependent*, not properties of the sign of reward alone: negative inherited motion can acquire useful rare behavior or improve broad competence while suppressing a particular other skill. No demonstrated non-KL-reducible intervention, no proof of universal nonlinear separability.

This does not foreclose a distinct capability-control question with a demonstrated operational payoff. If a different project uncovers the ability to transfer independently verified latent computations across failing paths, search there for counterfactual state compositions that solve a task neither parent solves, not another optimizer tuning cycle. Prioritize the independently authorized looped-reasoning and AlphaBound tracks. No follow-up compute from this closure audit.
