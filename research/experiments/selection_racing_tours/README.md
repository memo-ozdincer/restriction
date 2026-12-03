# Can one local move identify a tour worth finishing?

**A single early move identified the unusual winner that motivated the experiment. It did not improve the solver on fresh problems.** On 128 new clustered TSP50 instances the strongest simple baseline finished the shortest current draft first. With 16 full scans allowed per instance, it recovered the best achievable result within this eight-draft portfolio on 109 instances. The staged policy probed every draft once, prioritized current length minus last observed gain, and completed the selected descent. It recovered the portfolio best on 105 instances, beating the baseline on eight and losing on thirteen. The other 107 tied within 1e-6. Both consumed **1,772 full scans**, or 2,082,100 candidate 2-opt exchange evaluations. [Registered tests](PLAN.md) · [Complete measurements and controls](summary.json)

| Fresh clustered instances | Cap 8 | Cap 16 | Cap 32 |
|---|---:|---:|---:|
| Raw-shortest first, complete each tour | 2.633624 | 2.631285 | 2.629864 |
| Probe one move each, prioritize current cost | 2.639180 | 2.631986 | 2.629916 |
| Probe one move each, extrapolate latest gain, commit | 2.639562 | 2.631692 | 2.630187 |
| Probe one move each, extrapolate and re-rank every move | 2.639533 | 2.631872 | 2.629976 |
| Exhaust all eight descents | 2.629623 | 2.629623 | 2.629623 |

Values are mean Euclidean tour lengths; smaller is better. Under the primary cap, chronological complete starts averaged 2.63325 and round robin 2.63623. Running all eight descents needed 25.09 distinct full scans per clustered instance. On 128 fresh uniform instances, the full result, 5.688013, needed only 4.42 distinct scans on average. Many POMO starts reach the same cycle. At the 16-scan cap both raw-first and extrapolation matched the full result on all 128. The uniform panel leaves almost no opening for a better scheduler. [Clustered action histories](clustered.json.gz) · [Uniform action histories](uniform.json.gz)

## What happened to the 14-move winner?

Replay the previously reported clustered root 28. Its longest raw draft used 3.82490 distance units. The first exchange removed 0.70992, giving it the best extrapolated score. After eight opening probes the staged scheduler chose this draft and stuck with it. At the primary 16-scan cap it still cost 2.73675, worse than the baseline's 2.70809. At cap 32 it had time to finish at **2.67630**, whereas raw-first managed 2.70538. A policy that continually recalculated the same score moved away after its second edit and also ended at 2.70538. This case explains how early feedback can identify an eventual winner while making a poor decision under a shorter horizon. On the 128 fresh clustered inputs the proposed scheduler lost on mean cost at all three caps. [Original eight trajectories](../selection_transfer_tours/README.md) · [Scheduler replay on that case](diagnostic.json.gz)

## Experimental accounting

Each root has the same eight verified POMO TSP50 drafts, starting at cities zero through seven. Every policy observes the eight initial lengths for free and retains the best feasible cycle encountered throughout partial repair. Each paid scan scores all 1,175 candidate edge exchanges for the current cycle; certification that no exchange helps costs one scan too. Within each scheduler and root, a rotation- and reversal-canonical cache serves repeated cycle queries for free. No cache is shared across competitors. At each of the three caps all competing arms incurred the exact same total number of paid scans on each panel. The published times in summary.json cover local search and bookkeeping with precomputed distances and generated candidates. Counts of actual 2-opt evaluations are the primary compute comparison. Spreading the same repair budget across candidate basins differs from changing the number of learned proposals per root. Smaller overall budgets gave less opportunity to finish long descents. No new neural training took place.

Local Apple CPU, two PyTorch threads, deterministic greedy POMO checkpoint and coordinates, git base and dirty status archived in each compressed JSON. The two independent 128-instance panels use fresh seeds 329147 and 329148. All 256 coordinate hashes were distinct from each other and from the previous 128 cases. [Upstream POMO version, dataset construction and checkpoint provenance](../selection_transfer_tours/README.md). The prior observation remains a separate diagnostic.

Run experiment.py with the upstream model directory populated as in the linked POMO study, then audit.py. Python 3.12, PyTorch 2.15, NumPy 2.5 and a C++17 compiler were used. The independent verifier recomputes distances using math.dist, enumerates all 1,175 exchanges, matches every move, accounts for each cache hit and charged scan, and checks all 4,883 returned routes as legal Hamiltonian cycles. Local results and full proposal coordinates are versioned; no cluster jobs or live processes remain.
