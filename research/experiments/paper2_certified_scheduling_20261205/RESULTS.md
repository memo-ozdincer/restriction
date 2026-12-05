# L — proof-directed freezing of the frozen learned NAND executor

**Positive scoped systems consequence.** The original five-region certificate licenses a modified schedule that permanently freezes verified representations without requiring all nodes to continue synchronous recurrence. In four registered frozen circuit banks (52 input examples, 127,108 node outputs), every node output remains exact for every tested schedule. The short-circuit schedule cuts actual recurrent node updates by 6.79–39.32x versus full synchronous evaluation at its conservative certified deadline, and 3.96–9.84x versus a static depth-bound freeze. This is NOT an improvement over conventional discrete NAND evaluation or necessarily over a shorter empirical synchronous horizon.

| Bank | Dense deadline updates | Static depth freeze | Membership, both children | Membership + early zero | Dense / short | Static / short |
|---|---:|---:|---:|---:|---:|---:|
| 64-bit prefix add | 7,479,680 | 3,418,880 | 1,188,886 | 775,513 | 9.64x | 4.41x |
| 64-bit ripple add | 22,825,440 | 5,709,040 | 1,307,684 | 580,444 | 39.32x | 9.84x |
| 8-bit multiply | 7,832,160 | 2,935,600 | 808,884 | 370,254 | 21.15x | 7.93x |
| 10k-gate random layered DAG | 4,629,900 | 2,703,900 | 977,380 | 682,040 | 6.79x | 3.96x |

A known-zero child unlocked 9,486 / 3,797 / 6,456 / 5,472 early freezes, respectively. Frozen outputs must belong to a STANDARD five-box region of the correct bit, which is composable as a predecessor. Region checks and indexing still cost time; node updates are not total FLOPs.

## Exact scheduling corollary

Given the original certified global box and five labeled regions, start at native zero (or arbitrary admissible initialization). At each tick update every unfrozen node with the original transition and admitted independent additive disturbance, and retain permanently frozen vectors unchanged. A leaf can freeze on membership of its prescribed input region. A gate can freeze if (a) both predecessors are already frozen and certified, or (b) at least one such predecessor is logical zero, and its own vector belongs to one of the STANDARD gate regions bearing the correct NAND bit determined by that information. In (b) either possible other input yields true output1, so no oracle value is needed. A correctly labeled vector frozen in ANY standard region is sufficient for downstream induction: the original checker enumerates all 25 ordered predecessor-region pairs. No transition closure of the frozen node itself is needed because it no longer updates. Every active node stays in the global box, even with frozen predecessors. Leaves enter within 15 ticks. Induct on depth: by 15+5(d-1) true predecessor vectors are frozen in standard regions; an active depth-d gate enters its correct standard region within at most five updates under all allowed predecessor variations, and the scheduler freezes it no later than tick15+5d. This proves every output correct indefinitely at the same global deadline, and every earlier certified freeze logically correct. The same argument certifies static freeze at 15+5d without online state checks. This is a schedule-specific theorem (not a claim that arbitrary asynchronous schedules preserve correctness).

The real-arithmetic guarantee uses the existing perturbation and logit assumptions in the archived certificate. Floating point timing experiments use FP64, conservative inward-rounded membership endpoints; numerical equivalence to exact real execution is not formally established for this implementation. Actual observed all-node equality is an empirical check.

## Wall time and strong rival

| Bank | Dense fixed deadline seconds (no per-tick truth readout) | Static seconds | Short-circuit seconds | Measured dense-fixed/short | Classical exact topological seconds |
|---|---:|---:|---:|---:|---:|
| prefix add | .738 | 1.407 | .879 | .84x | .0253 |
| ripple add | 2.364 | 2.520 | 1.435 | 1.65x | .00191 |
| multiply | .958 | 1.132 | .398 | 2.41x | .0120 |
| layered DAG | .827 | .817 | .727 | 1.14x | .0185 |

Single shared-Mac timings (not paired isolated scheduler). Dense diagnostic measured first all nodes correct at ticks29/42/53/21, compared with complete certified freezes41/270/62/34. These dense first-hit times are NOT verified stopping rules; at an empirical short horizon dense can be much cheaper. Conventional exact topological logic is clearly faster on these tasks. Proved local-update savings vs a shared conservative deadline do not establish general practical inference speed. Main consequence is certificates license a new correct modified schedule and quantify actual work saved without sacrificing the finite theorem. Report the prefix wall loss, not only positive timing wins.

## Reproduction

Original seed42 learned 22-param weights, SHA in results.json, checked against existing NAND certificate. Original bank generator and exact truth from ../noise_nand_timing_certificate/timing.py, no new training. Local CPU commands OPENBLAS_NUM_THREADS=1 python3 run.py and python3 timing_control.py. Logs, full node counts and corrected stronger timing baseline saved; no GPU or remote jobs.
