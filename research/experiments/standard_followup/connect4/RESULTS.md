# When a one-move change switches the only winning reply

Starting from public Pascal Pons Middle-Easy positions at 22+ plies, we branched one legal nonterminal opponent move. Both siblings must have a single winning reply, the replies must differ, and neither can win immediately. An independent exact solver labels every candidate. We select the first eligible pair per parent before looking at either network head. Among 613 parents, 1,823 legal candidate children, and 287 unique-win children, 31 parents qualify. These are exact root move scores; winning the resulting game under the model's later choices is a separate metric. [Registered protocol](PLAN.md) · [Source and checkpoint provenance](../../standard_discovery_20261203/connect4/RESULTS.md)

| Decision rule | Correct children / 62 | Both siblings correct / 31 |
|---|---:|---:|
| Largest model's top policy move | 54 | 24 |
| Largest model's highest one-step successor value | 47 | 19 |
| Four-ply open-window search, first tie | 53 | 22 |
| Published-style PUCT, 64 simulations | 58 | 27 |

At 256 search simulations, native priors and uniform legal priors each found 59/62. They shared 57 successes and one miss, with two additional successes apiece. Both use the same frozen neural value function. Counted simulations can use different numbers of network evaluations because terminal leaves need none. [All pairs, scores, priors and visits](siblings.json) · [Within-panel comparison](population.json)

**The sibling pair that survived the strongest controls.** After history `361716714137776256457612`, the opponent can play 2 or 5. After 2, only 3 wins; 2 draws. After 5, only 4 wins. The policy assigns 5.53% to the winning 3 on the first board and 93.77% to winning 4 on the second. On the first, native PUCT at 4096 spends 4007 visits on the draw and nine on the win. Four-, six- and eight-ply classical heuristics all miss it. The mirrored board also fails through 4096. [Witness and visit histograms](witness.json)

At 1024 simulations we changed the prior at precisely specified locations. Counts below are visits to the sole winning action.

| Root prior | Descendant prior | Original difficult board | Mirror |
|---|---|---:|---:|
| Learned | Learned | 6, misses | 1, misses |
| Learned | Uniform | 6, misses | 1, misses |
| Uniform | Learned | **749, wins** | **931, wins** |
| Uniform | Uniform | 887, wins | 944, wins |

“Wins” denotes choosing the winning action. Root-only replacement also gets the easier sibling right. Replacing priors throughout the whole tree misses the easier sibling in the original orientation. Root-only replacement addresses the precise failure with a single change in this search. A deterministic root policy having a misleading prior, ordinary prior flattening, and changes in search allocation suffice to explain this case; it supplies no evidence of a new RL training method. [Factorial control](location.json)

**Transfer decision.** In the remaining disjoint 18–21-ply band, 239 parents gave 920 candidate children, 119 unique-win children, and 11 eligible pairs. Native, root-only uniform, and globally uniform at 256 all picked the winning reply on exactly the same 21/22 children (10/11 pairs). Retain the mirrored raw failure as an evaluation case. Cut a general search-improvement claim. Benchmark pretraining overlap for the public model is unknown. [Fresh transfer](transfer.json)

## Reproduction

Offline CPU inference on Apple Silicon, base 24101e2 with exploratory additions in a dirty checkout. Use the previous study's exact Pons solver binary, large ONNX file and Python environment. Set PONS_SOLVER to the binary and C4_AZ_SOURCE to the pinned model checkout. Run siblings.py, witness.py, population.py, location.py and transfer.py in that order. The inference graph, dataset and solver SHA-256 hashes and exact outputs are in siblings.json. No model fitting, RNG for selection, GPU, or cluster jobs. Selection on board score signs allows any winning move during initial labeling; uniqueness makes tie scoring in the solver unambiguous. Classical four-ply ties resolve to lowest column (the tie sets are saved). The search is our documented source-style implementation, not an official end-to-end tournament.
