# Deterministic k-best is an even stronger first-success baseline

Actual source and root/uniform hashes exactly match previous sibling failure-stop (same n6 fresh tasks, source weights,500 updates and native found-root likelihood). Trillium CPU3013351 def-zhijing debug, 192 allocated CPUs, COMPLETED21s exit0, one worker. Exact heap ordering by raw sum of row logits, no target-based priority. One128-distinct sequence per root (previous sampler uses two independent64 histories; this is stronger deterministic baseline but not redundant restart). Every output verified before stopping. Independent verification of all134,666 actual proposals and15,143 successful root-tasks, no duplicates within root, no charged padding; exhaustive full Cartesian order matches all3,957 archived snapshot candidate scores; all69,120 heldout labels checked, source/root/uniform digests match. Initial verifier scalar counter overflow corrected Python int only (no training change).

| First-success method | Actual verifier proposals | n6 p2 cycle/random/changed both /128 | n16 p2 | n64 p2 |
|---|---:|---:|---:|---:|
| Ordinary T1 |979,405|0 cycles|see sibling RL|0|
| Ordinary T4 |879,149|121/121/119|67/74/61|0|
| Failure-only stochastic |228,489|126/127/125|110/121/111|8/3/2|
| Deterministic k-best |**134,666**|126/127/127|110/112/108|3/4/4|

All p1 exact at every width for deterministic and failure-stop. Deterministic finds7143 p2 roots (6713 nonidentity), using126,666 p2 verifier calls and 448,666 p2 heap score pushes; p1 all8000 at first try. Process wall2.918s vs previous failure-stop2.24s and T4-stop1.90s (not independently matched exclusive node timings; no wall speedup). Deterministic saves1.70× proposals vs stochastic and6.53× vs T4-stop, with broadly similar n6 native behavior but weaker some n16 endpoints, both poor n64. Strongest prior reset still far superior wider generalization.

**Cull stochastic first-success as uniquely necessary.** The causal consequence is access past repeated high-probability wrong outputs. Deterministic k-best search is a stronger cheap alternative in this factorized domain; successful self-generated likelihood training is known. No distinct breakthrough method, no scale or extra training based only on n6. Exact outcome likelihood ranking is a genuine computational control, not target rank oracle. 
