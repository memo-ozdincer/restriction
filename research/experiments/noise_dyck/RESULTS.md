# Dyck-1: noise helps finite-prefix discrimination, not unbounded memory

All 16 corrected retry policies loaded with no updates. Paired fork/init
hashes and attempt/forward/backward/node-tick counts match. Independent
replay of all 1,296 archived evaluation panels matches every sampled
and greedy count, maximum probability roundoff 2.38e-7. Every verifier
label independently checked by repeated removal of adjacent () pairs.
See replay_analysis.py/json.

Mean exact expected binary correctness (%), four paired seeds:

| Length / ticks | Ordinary | Hidden .1 | Hidden .3 | Logit |
|---|---:|---:|---:|---:|
| 10 / 11 (native) | 91.79 | 92.97 | 95.70 | 90.23 |
| 12 / 26 | 84.96 | 86.91 | 89.45 | 74.71 |
| 16 / 34 | 80.47 | 81.97 | 86.71 | 73.42 |
| 32 / 66 | 73.63 | 72.27 | 76.17 | 66.40 |
| 64 / 130 | 72.26 | 70.11 | 75.39 | 63.09 |
| 64 / 260 | 72.26 | 67.95 | 75.39 | 63.09 |

High noise improves modestly on this class-balanced endpoint-controlled
bank. Seed-level width64 fixed 68.75/68.75/68.75/82.81%, hidden .3
68.75/68.75/82.81/81.25%. The mean gain is largely seed44, not consistent
paired superiority. Native length10 competence is high enough to make
a post-competence generalization comparison meaningful; not evidence
that every policy learned the intended counter. Suffix statistics
alone can classify many balanced strings.

## Hard matched-suffix bank

Each pair has one valid or invalid six-symbol prefix, then the exact
same randomly generated valid suffix. Both have equal total counts
and same endpoints. This requires preserving discriminative information
from the earlier prefix. A suffix-only classifier scores exactly half
across such a matched pair. Greedy correctly distinguishing BOTH words
per pair is stricter than marginal expected correctness.

| Length / ticks | Ordinary both correct | Hidden .1 | Hidden .3 | Logit |
|---|---:|---:|---:|---:|
| 10 / 11 | 64/256 | 118/256 | 182/256 | 64/256 |
| 12 / 26 | 68/256 | 92/256 | 136/256 | 53/256 |
| 16 / 34 | 22/256 | 22/256 | 44/256 | 18/256 |
| 32 / 66 | 0/256 | 0/256 | 0/256 | 0/256 |
| 64 / 130 | 0/256 | 0/256 | 0/256 | 0/256 |
| 64 / 260 | 0/256 | 0/256 | 0/256 | 0/256 |

Counts combine four seeds on the same paired banks (64 pairs per
seed). At length10/11 high noise improves exact matched correctness
62.49→85.54%; at12/26 63.28→76.56%; at16/34 54.30→58.59%.
At width32/66 every arm has identical greedy decisions for all
256 pairs; probability difference maximum high noise6.74e-6.
At length64/130 and260 every pair has exactly identical acceptance
probabilities across all policies: the early-prefix information vanished.
No evidence of a general unbounded nesting-counter algorithm.

Deep stress is a deterministic positive/negative word pair repeated
for numerical estimates. Fixed and high noise both attain 100%
exact through64/260; weaker conditions sometimes drop to87.5%.
This bank does not independently establish nesting-depth generalization
because the fixed pair has distinct suffix patterns.

Conclusion: high noise extends usable finite prefix range and native
competence in this specific recurrent recognition task, unlike binary
sort's stronger negative. But the controlled suffix bank decisively
rejects a claim of unbounded memory; broad balanced accuracy remains
compatible with short suffix reasoning. No further training in audit.
