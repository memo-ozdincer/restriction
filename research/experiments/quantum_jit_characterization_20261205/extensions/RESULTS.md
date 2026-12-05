# Competitive price of best just-in-time routing

Two deductive results, four registered computational probes. All fixed-order, free-end, unit adjacent SWAPs unless noted. Sources and compact raw output in this directory. No GPU, no cluster, local Python/NumPy CPU. The [primary unrestricted disjoint routing theorem](https://arxiv.org/abs/2305.02059), Ito et al. Proposition 2, establishes gap minus crossings; our result concerns best JIT relative to that exact comparator. No priority claim yet.

## 1. Exact disjoint price and constructive polynomial algorithm

[THEOREMS.md, Theorem 1](THEOREMS.md): for k pairwise disjoint ordered requests with intervals of their endpoints in the original line, let OPT=G-C (total endpoint gaps minus crossing pairs). The exact restricted optimum is

    JIT = OPT + 2 Σ_i min_{cut c in interval i} count(later pair intervals straddling c, except intervals containing i).

Pairwise accounting proves both necessity and sufficiency, because serving earlier requests leaves the relative order of all still-unserved tokens unchanged. Minimizing cuts independently gives an actual route. Immediate corollary is a **tight worst-case factor 2 over all widths**. All-crossing matching 1..k 1..k with median-removal request order approaches 2; for odd k ratio=2−1/k, even k ratio=2−1/(k−1). Ordered six-wire example OPT3/JIT5; ten-wire OPT10/JIT18. Free scheduling of these disjoint requests eliminates the overhead entirely.

| Wires | Matchings checked (all ordered words for indicated k) | Largest observed exact ratio |
|---:|---:|---:|
|2|1|none (OPT always0)|
|3|3|1|
|4|12|1|
|5|40|1|
|6|195|5/3|
|7|861|5/3|
|8|5,488|5/3|
|10 (k=5)|113,400|9/5|

Total 120,000 words, including dummy tokens for n<=8. Zero discrepancies against a separately implemented exhaustive JIT recurrence. All 251 words through six wires also checked against independent explicit 0-1 shortest paths (both unrestricted and JIT) using the historical replay solver. See disjoint.py, disjoint.jsonl, replay_independent.py, replay_independent.json.

## 2. Width-dependent general competitive upper bound

[THEOREMS.md, Theorem 2](THEOREMS.md): for arbitrary finite ordered streams, even repeated or overlapping gates, **JIT ≤ (2n²+4n) OPT**. The proof tracks a weighted inversion potential relative to an optimal unrestricted route; for the currently requested pair adjacent in reference layout, at least one endpoint-to-meet movement decreases potential by half the number of current intervening tokens. Each reference SWAP increases potential at most n²+2n. This is a constructive existence argument conditioned on the optimum trajectory, not a polynomial-time solution to NP-hard unrestricted routing. It is not a tight bound. It rules out unbounded cost ratio with growing stream length at fixed line width.

Local potential check covers every permutation and target-adjacent pair through width7 (24,328 positive-gap gate/layout cases); every adjacent reference permutation tested too. Exact integer checks pass. See check_potential.py and potential.jsonl.

## 3. General repeated-gate searches

Initial beam searched joint JIT/OPT suffix vectors through width7; direct independent replay:

| Width | Witness depth | Unrestricted | JIT | Ratio |
|---:|---:|---:|---:|---:|
|5|12|7|11|1.5714|
|6|3|3|5|1.6667|
|7|3|3|5|1.6667|

Second beam restricted all gates to adjacent labels in a single target order, so unrestricted may pre-route to that target then execute arbitrarily long stream without more swaps. Exact independent replay of final best ratio-lower-bound witnesses:

| Width | Witness depth | Unrestricted | JIT | Ratio |
|---:|---:|---:|---:|---:|
|5|5|3|5|1.6667|
|6|10|5|9|1.8|
|7|11|5|9|1.8|

No observed ratio>2; beam is not exhaustive and does not establish universal factor two beyond disjoint pairs. See beam.jsonl, target_beam.jsonl, replay_independent.json.

## 4. Permanent static-layout traps

A trap would imply unbounded best-JIT/OPT for a fixed graph: repeat an edge-order sequence known simultaneously feasible at one static layout. If no JIT route can reach any stable layout, every repetition costs at least one, while unrestricted can pre-route once. Tested all 142 connected unlabeled graphs through width6, canonical/reverse and up to 8 fixed-seed random orders of their full edge set. Total 1,386 graph-order combinations. Backward Boolean reachability to all stable layouts reached a fixed point containing every start for every tested order. No trap found. This is not a proof for arbitrary edge orders or larger hardware. See traps.py and traps.jsonl.

## Reproduction

Run search.py, disjoint.py, target_beam.py, check_potential.py, replay_independent.py, traps.py with Python3 and NumPy. Replay imports historical independent shortest-path routine from quantum_routing_graphs_20261205/replay.py; all other code local. Plans registered sequentially in PLAN.md before each probe; hashes in SHA256SUMS.
