# Exploration comparison outcomes

Completed records: [fragility panel results](../fragility_panel/results/fragility_exploration_compare/results).
All four new modes retained native full-word competence comparable to archived
controls, but only partial extrapolation in one or two continuations.

| Treatment | Width5/6 | Width8/12 | Width16/32 | Width32/64 |
|---|---:|---:|---:|---:|
| Ordinary | 98.87% | 23.23% | 1.69% | 0.065% |
| Hidden noise .1 | 99.16% | 46.99% | 5.34% | 0.259% |
| Hidden noise .3 | 98.96% | 99.97% | 99.94% | 99.876% |
| Logit noise .3-calibrated | 98.19% | 98.81% | 95.38% | 87.565% |
| Rare successful-word credit | 99.32% | 48.28% | 17.99% | 3.239% |
| Shuffled rarity control | 99.51% | 33.07% | 5.19% | 0.259% |
| Temperature2 | 98.41% | 61.68% | 33.20% | 25.910% |
| Entropy .02 | 99.08% | 36.81% | 7.34% | 0.324% |

These are exact expected complete-word success probabilities, three paired
continuation streams from one selected competent initialization. On width32,
the temperature result is exclusively one stream (77.73%, 398/512 greedy,
others zero), and rarity weighting gives 1.36/8.36/~0% on the three
streams. This suggests task-specific rarity selection can help relative to
arbitrary same-credit weighting in this small panel, but it is not the
same intervention as excluding dominant successful mathematical reasoning
paths. Arithmetic has only one correct output per input. Pure action
temperature occasionally yields a strong generalizing computation, while
higher internal noise consistently did so in the three historical streams.

All 12 new endpoints independently reloaded, final optimizer/moment and RNG
hashes checked, original paired task/RNG/fork/budget hashes matched archived
fixed/noise/logit anchors, and 48 final evaluator panels replayed exactly in
sampled/greedy counts (max exact-probability discrepancy 2.83e-8 on local
Apple/remote AMD). No extra training or held-out selection. No claim that
all novelty or diversity methods are inferior to noise.
