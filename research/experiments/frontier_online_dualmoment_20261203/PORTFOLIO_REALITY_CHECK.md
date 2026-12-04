# Posthoc portfolio reality check (no new training)

For each of the 91 heldout rare roots, native exact shortest-hit q is already known for each of twelve optimizer runs. For independent native sampling once from every member, exact portfolio pass probability is

\[
Q(\mathcal P)=\frac1{91}\sum_i \left(1-\prod_{m\in\mathcal P}(1-q_{mi})\right).
\]

This is *not* mean q, max q, greedy union, a trained policy or a proposed deployable selector. The product assumes independent sampling uniforms and exact terminal verification, not independent model weights. Calculations use preserved per-root values in summary.json. All comparisons retrospective on the same panel.

| Portfolio | Native attempts per root | Exact portfolio pass (%) | Best single checkpoint repeated same budget (%) |
|---|---:|---:|---:|
| 6 variants, seed812603 | 6 | 27.0776 | 25.8038 |
| 6 variants, seed947221 | 6 | 26.8799 | 25.3392 |
| All 12 runs | 12 | 29.0284 | 26.3730 |

The apparent +1.27, +1.54 and +2.66 pp diversity increments require 6 or 12 separately trained models versus one. They therefore do not isolate optimizer-specific basin diversity at matched training compute.

## Same-size, matched training-count portfolios: two policies

| Pair class | Pair count | Mean portfolio pass (%) | Best pair (%) |
|---|---:|---:|---:|
| Same optimizer, different seed | 6 | 24.0117 | 27.4056 |
| Different optimizer, same seed | 30 | 23.9824 | 26.4927 |
| Different optimizer, different seed | 30 | 24.5437 | 27.6744 |
| All different optimizer pairs | 60 | 24.2630 | 27.6744 |

Best same-optimizer pair is firstonly across both seeds, 27.4056%; best mixed optimizer pair is firstonly seed812603 + signed seed947221, 27.6744%, only +0.269 pp and both posthoc selected. Pair means are descriptive: pairs reuse models, not independent trials. Merely varying optimizer within a seed fails even the mean same-optimizer/different-seed comparison, while cross-seed mixed optimizer gives a modest +0.532 pp mean; these cannot establish a large optimizer-specific unique basin effect.

At q≥.9, at least one member reaches 24/91 roots in the all-model portfolio, versus best individual 21/91. No model satisfies its final broad retention floor, and portfolio broad competence was not estimated here (stored per-root broad q unavailable; only broad mean reported). Do not treat verifier-at-test portfolios as recovered single-policy capability.

## Strongest trajectory witness

Training root13609 has eight scheduled groups in seed812603 and four in seed947221 (same root schedules within seed). Ordinary signed, positive-only, first-only and both memoryless variants never hit it. Independent dual EMAs:

| Seed | Update | Verified hits out of128 |
|---|---:|---:|
| 812603 | 89 | 1 |
| 812603 | 110 | 5 |
| 812603 | 126 | 102 |
| 812603 | 128 | 109 |
| 947221 | 137 | 1 |
| 947221 | 147 | 89 |
| 947221 | 155 | 120 |

First hit in both seeds is exact [5,11,2,10,8,3]. Thus we observed reproducible *alternative access followed by ordinary online amplification*, not just stochastic one-off success. However dual's aggregate final performance is inferior to conventional signed on both seeds. The root was included in training, not heldout; identity of amplified route does not imply reusable new algorithm or capability. A single absorbing rare solution can change its own future sampling distribution.

## Functional-space projection: what is, and is not, justified

A function-valued optimizer constraint is not established by signed/positive moment cosine or by the one repeated root. Parameter-space orthogonality is not function-space orthogonality: for frozen probe outputs f(theta), a local parameter update d changes functions approximately Jd, and the covariance metric J^T J can be rank-deficient or badly conditioned. Projecting a gradient in Euclidean weight space may preserve neither probe logits nor verified behavior. Projecting Jd to zero on finite probes can leave gradients large in unconstrained directions; nonlinear/finite updates break first-order guarantees. A step whose logits barely move can still flip a narrow action margin and alter entire trajectory outcome. Probe selection, scale, number and output weighting determine what is protected, and a too-rich probe set could freeze novel capability acquisition. No hidden-state oracle, heldout-derived protection or process reward is justified.

An honest future gate, if independently motivated: prospective TRAINING-only calibration probe panel and independently reserved evaluation. Same exact starting weights, optimizer moments, rollout budget, seed schedule and actual positive/signed objectives. Compare (1) source optimizer, (2) matched-norm Euclidean projection, (3) training-probe functional/Jacobian projection, (4) strongest simpler retention anchor/no-change control. Equalize actual step norm or explicitly compare norm-retention frontier; charge JVP/VJP, optimizer steps and verifier calls. Require functional projection to reduce actual post-step probe drift at equal norm while improving independently heldout native rare q and preserving broad q across two prospectively disjoint runs, relative to all strong controls. Explicitly audit linear prediction vs observed finite-step effect, off-probe margins, and whether optimizer-state updates reintroduce blocked direction. If only calibration panel improves or no matched-budget advantage, cull. A portfolio-specific gate instead compares mixed optimizers vs same-optimizer independent-seed sets at matched training+inference budget, verifies broad portfolio competence or distills at equal cost, and tests a selector on a new independent panel. Current 6×2 data support neither major claim.

Additional matched-budget accounting: all12 portfolio has 24/91 q90-supported roots, mean per-root oracle maximum q28.4677%, 12 native attempts/root and 3,932,160 training proposals (12×327,680). Firstonly same-optimizer pair has 22/91 q90-supported roots, oracle maximum q27.3644%, 2 native attempts/root and 655,360 training proposals. Thus the best two-model portfolio already captures most of the apparent twelve-model complementarity with one sixth the training and inference budget. Greedy root union is unavailable from stored summary (exact greedy per-model counts, not per-root greedy IDs); no new forward replay run. Oracle max assumes unavailable target-dependent model choice and is diagnostic only. 
