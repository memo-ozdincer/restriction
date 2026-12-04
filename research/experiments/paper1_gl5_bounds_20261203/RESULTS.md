# Complete GL5 lower-bound census — complementarity survives

All 9,999,360 invertible 5×5 binary matrices visited by exact shortest-path BFS; every bound checked against exact distance. GL4 positive control reproduced all previous counts. Unit CNOT, no ancilla, fixed wire ordering.

| Width | Matrix count | Changed row bound tight | Missing-control tight | Literal BFJ tight | Combined max tight | Added optima over BFJ |
|---|---:|---:|---:|---:|---:|---:|
| 4 | 20,160 | 1,797 | 10,841 | 13,684 | 15,844 | 2,160 |
| 5 | 9,999,360 | 48,771 | 1,907,851 | 2,376,038 | **3,300,218** | **924,180** |

GL5: 23.7619% → 33.0043% exact (+9.2424 percentage points; 38.90% more certified optima than literal BFJ). Zero violations across all 4 bounds on every map. Missing-control strictly stronger than literal BFJ on 1,571,002 maps, weaker on 3,374,452. The complete distance histogram and confusion matrices are saved, not individual 10M states. Local Apple CPU: 2.005 seconds C++ census internal loop (not including build); no cluster resources.

## Published discrepancy, independently retained

[Bu–Fan–Joo arXiv:2408.07898](https://arxiv.org/pdf/2408.07898) Table I gives 23.1% tight at GL5; Figure XII counts exactly 2,313,398. The exact **distance histogram** agrees in every cell with our BFS after preserving table layout (the isolated 12 count is at size9, not7). But the literal theorem transcription gives 2,376,038 tight. Removing the transpose strengthening, which reproduces every GL4 cell, gives 2,344,718 GL5 (23.4487%) and max 3,294,398 (32.9461%). Neither reproduces the published GL5 lower-bound distribution. No authors' implementation was available in this run. We retain the exact same stronger literal theorem baseline and report discrepancy rather than compare only against the weaker published headline. Full cell deltas in published_comparison.json; no claim that the paper is incorrect.

**Decision:** dimension5 complementarity is established; the next worthwhile question is whether it provides a genuine exact solver speed advantage at dimension6–8 under matched strongest bidirectional/transposition caches. No extrapolation from certification rates to solver speed, no global optimal synthesis complexity claim.
