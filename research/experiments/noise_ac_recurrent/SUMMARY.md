# Andrews–Curtis hidden-noise search policy: discovery-cycle conclusion

The intervention produces **limited, non-scaling improvements**, not the
NAND-like leap. Exact H64 hitting probability on the full 124 held-out
nonrepresentative barrier roots:

| Starting model | Frozen | Recurrent ordinary | Noise .1 | Noise .3 | One-tick MLP continuation |
|---|---:|---:|---:|---:|---:|
| From-scratch tied recurrent | 0.006% | 0.297% | 2.242% | 2.373% | — |
| Exact warm-start historical MLP | 14.985% | 14.148% | 16.131% | 15.387% | 15.455% |

Fresh recurrent architecture initially loses routine native competence, so
the archived MLP warm-start is the decisive corrective comparison. By
zeroing the recurrent matrix, all original state-action distributions
match bit-for-bit. All four archived ordinary MLPs used without selection.
Native train-moderate competence is maintained (87.4% frozen, 87.2–89.9%
after training). Noise .1 yields only a +1.98 pp H64 mean over matched
recurrent ordinary, +0.68 pp over MLP continuation. Noise .3 produces
less success than .1 and matches MLP continuation. The earlier adaptive
failed-trajectory revival had 25.91% exact H64 under a different training
procedure and architecture. Do not claim noise beats it.

Extended inference horizon and internal recurrence do not rescue search:
warm cap11 .1 noise H128 17.23%, ordinary 14.94%. Internal ticks
3→12 actually decrease noisy performance (.1 16.13→15.45%, .3
15.39→13.19%). Random hidden initialization at the first decision
changes exact expected success little in every arm, so there's no
differential local robustness evidence analogous to NAND's invariant
regions. Native one-step MLP remains comparable.

Cap extrapolation: the exactly enumerated cap12 graph with fixed original
word encoder (each relator length<=10) has 577,188 states and 1,440
new length11 barriers requiring a total-length12 excursion. 45 canonical
groups; 16 matched pairs. All warm-trained models remain effectively zero
on these newly feasible barriers: H64 frozen 0.062%, ordinary 0.010%,
noise .1 0.002%, noise .3 0.010%, MLP 0.015%. Even H128 ≤0.18%.
Changing the legal move mask also hurts older barrier roots, so cap12
is an environment expansion, not pure length extrapolation.

The problem is genuine finite mathematical search, not execution of a
supplied solution graph. But exact BFS solves these finite graphs;
this is a generalization diagnostic for learned policies, not an advance
on the Andrews–Curtis conjecture, published large-instance solving or
external SOTA. Negative results argue against treating internal hidden
noise as a universal mechanism for discovering mathematical strategies.
No further repetition recommended absent an architectural or credit
assignment hypothesis with discriminating tests.

Detailed records: RESULTS.md, SCALE_RESULTS.md, WARM_RESULTS.md,
WARM_SCALE_RESULTS.md; all 4 cluster jobs exit 0 and raw archives checked.
