# How early must a 12-layer construction depart from the published 28-channel network?

**Keeping Wang’s first eight layers requires exactly five more.** The published suffix attains five. We excluded four independently of comparator choices, reflection symmetry and comparator count. We also excluded four after every tested single addition, deletion or substitution in layer eight. Arbitrary changes to layer eight or earlier are still open. These are local finite results. The 13-layer construction and its symmetry, greedy and SAT search belong to [Wang](https://arxiv.org/html/2511.04107v2). SAT completion of fixed prefixes is an established approach. [Bundala et al.](https://doi.org/10.1016/j.jcss.2016.09.004)

## The 25 original inputs

After eight layers, 480 distinct binary states are reachable. Output 9 (zero-based) must detect whether there are at least 19 ones. Four comparator layers mean that output's final Boolean operation is AND or OR of two monotone functions, each reading at most eight prefix wires. Allowing *any* such functions relaxes the network constraints. On 25 particular original input strings, even that relaxed gate cannot answer correctly. Remove any one of the 25 and the relaxed test becomes feasible on the other 24. Those drop-one witnesses do not guarantee physical sorting networks. The independent audit saves the original inputs, replays their eight-layer computations, and constructs the relaxed functions for each deletion. [Independent audit and exact witnesses](../sort_completion_audit/README.md)

The calculation started with an exact test for any adjacent 2→1 layer replacement among all 12 positions. Every position failed. In the last window two examples suffice. One requires moving a lone misplaced one from wire 17 to 20; the other needs wire 20 to 21. One matching cannot use wire 20 twice. All histories and deletion-minimal failing sets are saved in w01.json through w12.json. The SAT synthesizer and verifier were checked against 300 four-wire exhaustive cases and the full published network.

## Where the reasoning changes

| Fixed prefix | Reachable words | Largest number of individually necessary wires for one output | Layers left at target depth 12 |
| --- | ---: | ---: | ---: |
| 7 | 692 | 20 | 5 |
| 8 | 480 | 15 | 4 |
| 9 | 240 | 12 | 3 |
| 10 | 120 | 8 | 2 |
| 11 | 63 | 4 | 1 |
| 12 | 40 | 2 | 0 |

Two reachable words differing only on wire i and having opposite output labels establish dependence on i. Each comparator layer at most doubles the wire count that a given output can depend on. This argument alone excludes all depth-12 completions after cuts 9 through 12. At cut eight it allows 16 wires.

We enumerated every pair of eight-wire supports that together cover the 15 mandatory wires for each of six output channels. Neither an AND nor an OR of monotone functions on those sets can classify the reachable rows. For an AND, every negative row needs a child that can reject it while accepting all positives. On that child's wires, each positive must have at least one distinguishing one absent from the negative. The OR criterion is dual. There were 109,395 unordered pairs per mode per output. A second encoding used only adjacent weight classes and excluded eight individual channels. Every channel passed the relaxation at published depth 13. At cut seven every channel passed the single-split test for target depth 12. Unfolding one more level on channel 11 rejected one of six gate shapes and hit its 15,000-conflict budget on the other five. Cut seven remains unresolved. [Dependencies](cones.json) · [Support enumeration](supports.json) · [SAT results](split.json) · [Bounded search](two_level.json)

We tested all 478 legal one-comparator edits to layer eight plus the original. These yielded 71 distinct residual sets, all excluded by the single-split test. Six edits even reduced the reachable-state count below the original 480, with a minimum of 468. The number of reachable rows alone does not certify room to remove a layer. A faster end-to-end construction using this filter remains unmeasured. [All edits](neighborhood.json)

## Reproduction

Local Apple arm64 CPU, Python 3.12 for SAT, python-sat 1.9.dev25 (CaDiCaL 1.9.5), NumPy 2.4.2 for vectorized reachability. Deterministic, no training, seeds or GPU. Initial git base 0bf3584 with concurrent unrelated work visible. Network data are transcribed from [N28L159D13](https://bertdobbelaere.github.io/sorting_networks.html#N28L159D13) in ascending comparator convention. Wire zero is the low-order bit. The first layer’s fourteen disjoint comparators give exactly 3^14 output words. Each later set was obtained by executing its comparator layer on the entire previous set and deduplicating.

From this directory run validate.py, probe.py once per zero-based window 0 through 11, cones.py, support.py, split_sat.py, two_level.py and neighborhood.py under Python. The plans specify the chronology, feedback and termination rules. [Registration](PLAN.md)
