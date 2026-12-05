# Anticipation budget: exact path formula and sharp asymptotic extremum

**Main new results (analytic, not extrapolation):**

1. [PATH_THEOREM.md](PATH_THEOREM.md): exact A(P_n)=max(0,ceil(n(n−1)/4)−n+1) for all n≥2. Per-state quantity J is exactly the high/low interior crossing count (or its complement) in nearest ascending/descending orientation.
2. [BROOM_STRONG.md](BROOM_STRONG.md): explicit broom tree with n=m+2 vertices requires at least binom(n−2,2) anticipatory swaps in a single gate of every optimum. The same witness has orbit cost m(m+1)/2−1 and earliest possible gate adjacency on any shortest orbit path is at the final swap. A standard spanning-tree leaf-placement upper bound gives max A(G)≤binom(n,2)−1. Hence **max over connected n-vertex graphs A(G)=n²/2−O(n)** with sharp leading coefficient 1/2. Proof exploits quotient list with two leaf slots freely reorderable, projects out largest labels one by one, and uses equality to constrain every optimal route.
3. [FAMILY_THEOREMS.md](FAMILY_THEOREMS.md): diameter-two hub-brooms need at least n−6 anticipatory swaps; all diameter-Δ graphs upper O(nΔ). Thus maximum among diameter2 graphs Θ(n), despite exact local radius2 recognition of zero-budget class. Narrow ladder grids 2×m have Θ(n²) budget (explicit lower floor((m−2)²/4)), rectangles with growing dimensions admit corresponding Ω(n) near-square lower; arbitrary square-grid asymptotic not settled.

## Independent exact path verification

Exhaustive multi-source hardware-layout BFS and per-gate DP compared with the closed form for every permutation and consecutive target pair n2..9. No mismatches across 3,219,686 cases.

| n | A(P_n) |
|---:|---:|
|2|0|
|3|0|
|4|0|
|5|1|
|6|3|
|7|5|
|8|7|
|9|10|

Source verify_path.cpp; path_verification.jsonl retains maxima and witnesses.

## Selected width8/9 exact full graph budgets

These are not a census over all such graphs. Full factorial hardware-layout orbit BFS and exact per-gate DP, using unchanged historical families/anticipation.cpp; inputs and output retained.

| Family | n=8 | n=9 |
|---|---:|---:|
|Path|7|10|
|Broom2|15|21|
|Broom3|10|15|
|Universal hub + broom2|7|8|
|Balanced double-star|4|9|
|Heap-shaped binary tree|12|14|
|Triangle attached to path tail|15|21|
|2×4 ladder (n8), 3×3 square (n9)|5|6|

The broom2 values motivated the stronger family proof; the general extremal leading coefficient is now certified independently of these finite maxima. We do not assert the precise all-n global maximum or exact all-n entire broom maximum.

## Independent stronger broom witness replay

Pure Python physical-layout BFS, actual automorphism membership by checking all hardware edges, and DP for both minimum nondecreasing count and minimum possible swaps until first adjacency along ANY orbit geodesic.

| Stem m | Total n | Orbit distance d | Minimum anticipation J | Earliest adjacency |
|---:|---:|---:|---:|---:|
|3|5|5|3|5|
|4|6|9|6|9|
|5|7|14|10|14|
|6|8|20|15|20|
|7|9|27|21|27|

All m≥3 finite tests above match proof, two leaf orbit choices accounted for by direct edge-preserving permutation test. Full minimum-prefix trajectories saved in broom_verified.json. Source broom_witness_check.py.

## Reproduction

From this directory:
- `c++ -O3 -std=c++17 verify_path.cpp -o verify_path; ./verify_path`
- `c++ -O3 -std=c++17 ../../quantum_jit_characterization_20261205/families/anticipation.cpp -o anticipation; ./anticipation < families_inputs.txt`
- `python3 broom_witness_check.py`

Local Apple CPU; no cluster allocations, training or manuscript edits. Historical parent theorem and exact recurrence at prior quantum commit b4875779. Family source input generation deterministic (edge masks in families_inputs.txt). Source checksums in SHA256SUMS; unchanged historical anticipation.cpp provenance hash in HISTORICAL_SOURCE.sha256.
