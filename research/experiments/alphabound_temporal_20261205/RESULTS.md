# When the missing-control count forces a pairing

On all 9,999,360 invertible five-wire maps, the new certificate makes 1,261,860 additional distances exact beyond max(literal BFJ, F29, one-host). Exact coverage rises from 3,677,893 to **4,939,753 (49.40%)**. Of the new exact answers, 1,200,820 are among the 2,258,310 also obtained by checking every possible first gate. The other **61,040** are missed by that one-step check. The union of the structural certificate and full backup certifies 5,997,243 optima. The six-wire repair solver used 26.0% fewer nodes. The seven-wire test found a smaller effect that depended on target depth.

## Certificate and proof

Fix a unit-cost, ancilla-free CNOT circuit with labeled wires from the identity to M. Let r count changed rows. For each changed row i let its required control be the XOR of its initial and final values. Let D be the set of distinct required controls absent from **all** initial and final row values. Let d be its size. F29 gives a lower bound r + ceil(d/2).

Suppose d = 2k and a circuit of length at most r+k exists. A changed row written just once must use its required control. Each such control in D must therefore appear as a temporary row value somewhere in the circuit. Across the entire circuit at most k intermediate row occurrences are possible: subtract the last write on each written row from the gate count, and at least r rows were written. Every member of D that does not occur as a temporary must instead be the required control of a changed row written at least twice. At most k changed rows can be written at least twice.

Covering 2k distinct labels forces equality in both counts. Exactly k changed rows are each written twice, every other changed row is written once, and every unchanged row keeps its original value throughout. The k twice-written rows have distinct required controls in D. The remaining k missing controls must occur as the k distinct temporaries, each held by one twice-written row. In particular, no missing label can fill both roles.

For each assignment of hosts and temporaries, let x be the temporary on host i. The controls for its two writes must be initial[i] XOR x and final[i] XOR x. Both controls must occur on **other** rows, either as endpoints or as one of the other assigned temporaries. If every assignment fails this test, at least r+k+1 gates are required. The test relaxes the order of availability, so accepting an assignment only leaves the original budget open. The same proof applies to the transpose by reversing and transposing the elementary gates. The theorem holds for arbitrary width. The archived C++ evaluator packs up to six wires; the independent Python evaluator handles seven. The implementation adds this test for even d >= 4. It leaves the existing one-host certificate in place.

This is a hand-derived necessary condition. Enumeration searches for a consistent assignment or certifies that none exists. No learned theorem discovery or priority claim follows.

## Census and solver costs

| GL5 arm added to the host portfolio | New exact | Also exact under full one-step backup | New exact outside that backup |
|---|---:|---:|---:|
| Forward and reverse temporal availability, at most one extra write | 960 | 960 | 0 |
| One fixed column triple plus transpose | 26,168 | 22,576 | 3,592 |
| All column triples plus transpose | 255,560 | 219,880 | 35,680 |
| Saturated missing-control pairing | **1,261,860** | **1,200,820** | **61,040** |
| Full one-step backup | 2,258,310 | 2,258,310 | 0 |

Every candidate was exhaustively checked against exact BFS with zero overestimates on GL4 and GL5. Saturation strictly raised 1,741,100 GL5 bounds and closed 724 additional GL4 optima (all 724 overlap the backup). The structural certificate covers 53.17% of the GL5 optima supplied by the one-step backup beyond the host portfolio. It closes 19.96% of all states still loose under that portfolio. For row bitmasks [18,1,16,9,21], the original portfolio and one-step backup give seven, the new forward test proves eight, and independent two-sided BFS supplies a replayed eight-gate circuit in transfer.json.

**Six-wire repair.** Same radius-eight solver, cache, windows, order of gates and 773 drafts. Every arm matched every frozen circuit and passed all-input verification. In the saturation comparison the first host pass was warmup. Measured host → pairing was 77.50 → 72.28 ms wall and 52.62 → 49.49 ms native; in reverse order pairing vs host was 71.00 vs 73.58 ms wall and 48.72 vs 50.77 ms native. Nodes fell from **526,636 to 389,487**. The timings cover short workloads on a local M1; the node counts and circuit digest were identical across timing orders. Retain the pairing certificate for this workload.

The temporal check saved just 208 nodes. Its first timing comparison included a slow initial baseline pass and its reverse native comparison lost. The full successor check saved 202,940 nodes but made 320,457 additional child-bound calls. In the warmed projection comparison its wall time was 86.57 and 84.23 ms, versus 85.41 and 106.09 ms for the paired host runs. The fixed and full projections took 90.87 / 82.58 ms and 106.93 / 83.33 ms with a reused table; add 18.50 ms per workload to build the six-wire table (234,360 reachable states, 262,144 distance bytes). Neither projection passed the two-order charged-time gate. The complete-set variant made 499,479 lookups and used 486,983 nodes. The table is a classical pattern-database control. An unrestricted search and any chosen three-column projection start at corresponding identity columns; every gate projects to a unit-cost move or a no-op, proving admissibility. Wire relabeling lets every column triple reuse the same table.

**Seven-wire whole-map search.** The certificate removed no nodes on the original 32 seven-gate targets (1,925 in both arms, approximately 46 ms). On 16 new nine-gate targets it reduced nodes from 2,075 to 1,992 (4.0%); forward-order total time was 61.28 vs 59.02 ms and reverse-order pairing vs baseline was 58.40 vs 60.14 ms. All 48 optimal lengths agreed with independent unrestricted BFS balls and construction upper bounds. This small transfer check supports a depth-dependent benefit; it does not measure hard random GL7 synthesis.

## Reproduction and provenance

Starting commit 8ea5ed63, clean before registration. Local Apple M1 CPU. Preflight indicated the known unavailable cluster training dependencies. No model, training, GPU, scheduler job, archive or Lean pass@N applies. All runs used deterministic BFS or fixed archived inputs, with seeds 70507 and 70509 for the two seven-wire target sets. The plan files record the hypotheses in execution order. All historical inputs remain at their original paths. The source and compact evidence are tracked; the search tables are regenerated in memory. No training checkpoint is required.

From this directory, compile census.cpp with C++17 -O3, then separately with -DSATURATED, and compile projection_census.cpp with the same optimization. Run each executable. The candidate-only column was initially named temporal_only in the temporal output. Projection histogram mask bits represent fixed triple, all triples and full backup, respectively, on the residual only. Run repair.py, projection_repair.py, saturation_repair.py and transfer.py with Python 3. The first projection and saturation repair records are warmups. The per-arm request timer includes protocol overhead and excludes the independent replay, which runs for every output. The projection runner prints its separate native build cost. The source and output checksum manifests, Python/C++ versions, gate witness and per-arm counters accompany this report. No historical solver or training code was changed.
