# Does local-repair behavior say where to spend the next four proposals?

**Drop the shared allocation rule.** With a fixed total budget of six proposals per root, an oracle that assigns eight proposals to half the roots and four to the rest recovers the full eight-proposal result on every panel. The early costs provide little reliable guidance about *which* half. [Registered test](PLAN.md)

All first-four proposals have already been generated, verified and locally optimized. A single dimensionless rule selected on 100 public Gold8 CNOT matrices gives priority to roots whose other finished drafts tie with their best finished cost. This beat three other predeclared scores on Gold and was frozen before replaying the three evaluation panels. The first four features require no later tours, circuits, costs or optimum labels. A uniform random half has known exact expected cost, halfway between the four- and eight-everywhere means.

| Panel | Roots helped at all by proposals 5–8 | Balanced six | Random half, expected | Fixed early rule | Oracle half |
|---|---:|---:|---:|---:|---:|
| Gold CNOT, calibration | 32/100 | 18.44 | 18.505 | 18.41 | 18.26 |
| Locked CNOT | 41/100 | 18.43 | 18.59 | 18.47 | 18.26 |
| Uniform TSP50 | 4/64 | 5.71580 | 5.71614 | 5.71580 | 5.71580 |
| Clustered TSP50 | 17/64 | 2.60768 | 2.60795 | 2.60859 | 2.60684 |

Costs are verified CNOT gate counts or Euclidean tour lengths, with lower values preferred. The equal-budget six baseline uses the next two ordered frames for each target. On held-out CNOT it captures 49 of the oracle's 66 possible gates saved compared to four everywhere. The proposed rule captures 45. On uniform tours both capture 100% of the oracle gain. On clustered tours six everywhere captures 62% while the proposed rule captures 21%. All three evaluation panels were used for different experiments previously. This replay evaluates a newly registered allocation hypothesis on existing paths. [Every root, score, decision, rival and oracle](results.json) · [Gold rule selection](calibration.json)

At the budget cutoff on Gold, 73 of 100 had the same priority; on locked CNOT 75 did. The fixed seeded tie break was favorable on both. Analytically averaging all tie breaks gives 18.431 on Gold and 18.507 on locked CNOT. This underscores how little reliable signal the calibration win supplies. A second evaluator verified that each deployable rule really allocated half the roots and checked the oracle against the unrestricted eight-proposal costs. [Independent arithmetic](checks.json)

These comparisons equalize proposal attempts. Sequential gate counts vary across circuit drafts. POMO batches starts across shared forwards. No timed speedup, new RL training, or causal claim about consensus follows. The oracle ranks targets by their *realized* improvements and is unavailable to a solver. Inputs and verifier details are in the [CNOT proposal and finish audit](../consequence_critique/README.md) and [POMO tour audit](../selection_transfer_tours/README.md). Original circuit failures consume a proposal slot and only verified costs enter the minimum. Every root had at least one verified pilot outcome. To reproduce, run `python3 evaluate.py calibrate`, `python3 evaluate.py test` and `python3 check.py` from this directory. Allocation uses random.Random(901887) solely for the public tie-breaking permutation and fixed-random comparator. Local CPU, deterministic arithmetic, no model loading.
