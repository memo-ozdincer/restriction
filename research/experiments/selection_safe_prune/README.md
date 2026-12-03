# Certified pruning for linear reversible circuits

A local search over six-wire windows found shorter circuits in a frozen eight-wire AlphaCNOT portfolio. A mathematically certified lower bound reduced an otherwise identical radius-eight search from 2.37–2.89 s to 0.095–0.124 s on the local Apple CPU. Both solvers produced the same gate sequences in all 773 drafts. The paired wall times include subprocess communication and Python verification. The six-wire database build takes another ~0.017 s once per process. The search does no neural inference.

| Operation on already five-wire-optimized drafts | Mean best gate count, across 100 targets |
|---|---:|
| Starting drafts | 18.60 |
| Six-wire rewrites, replacement length ≤6 | 18.52 |
| Reverse then forward five-wire compiler | 18.38 |
| Repeat reverse then forward until fixed | 18.37 |
| Six-wire rewrites, replacement length ≤8 | 18.19 |
| Repeated reverse/forward followed by radius-eight | 18.09 |

Every output was compared with the target on all 256 possible inputs. The radius-eight search saved 462 gates summed across the 773 candidates. It beat a single reverse/forward pass on 25 targets, tied on 63 and lost on 12. For example, target index 1, draft index 2 started with 19 gates and ended with 17. All the target's drafts remained at 19 or more after reverse/forward to fixed point. Different tie paths matter: taking the per-target better of the single pass and independent six-wire search yields 18.06.

## Why the lower bound works

Represent a local n-wire circuit by its invertible binary matrix M. One CNOT adds one row to another. Start from the identity. Every row i ending in a different value must be written at least once; call the number of such rows r. Mark its final write mandatory. Every other write counts as extra.

For a changed row written just once, its control must contain vᵢ = Mᵢ XOR eᵢ at the time of the write. Count the d distinct required forms vᵢ absent from every initial and final row. Each such form either belongs to some changed row written more than once, or had to be created as a temporary by an extra write. A single extra write can account for at most one form in each way, through its recipient row and the value it produced. Therefore any circuit costs at least r + ceil(d/2). Transposing the matrix preserves CNOT length by transposing the elementary gates and reversing their order, so the maximum of the two directional bounds is valid. The certificate assumes zero ancillary wires, all-to-all connectivity, a specified wire ordering, and unit CNOT costs.

On all 20,160 invertible four-wire maps, the bound exceeded the changed-wire bound on 18,363 and exactly matched the true optimum on 10,841 (53.8%) versus 1,797 (8.9%). It never exceeded the optimum. The argument works at any wire count. The computational implementation uses six-bit rows. No prior-art priority claim is made here.

## Search and negative controls

The six-wire compiler gathers legally commutable windows with ≤12 gates, on exactly six distinct wires. It reconstructs a shortest local replacement up to the chosen cap using a 110,626-entry radius-four BFS ball and a bounded search from the queried matrix. The radius-eight searches both omit immediate cancellation and prune one order of commuting gates. Both prune recursively with the changed-wire bound; the treatment adds the missing-control bound at each visited state. Exact BFS membership lookups dropped from 1,370,596 to 4,733. Hardware timing was repeated in opposite solver order. A global optimum for the eight-wire target is unknown.

At five wires, exact distances were already cheap. Endpoint and singleton bounds cut distance-table reads from 1,387,994 to 119,781, yielding identical edit-by-edit trajectories but slower native times (0.076–0.077 s versus 0.047–0.058 s with matched enumeration). Keeping only longest-prefix ties changed the final portfolio from 18.60 to 18.61. At six wires and replacement cap six, the changed-wire bound cut probes by only 0.6%. The computational benefit arose when the bound was evaluated recursively during deeper search. The experiment establishes a downstream benefit for supplied neural drafts. It provides no evidence about RL gradient dynamics or an advantage over mature global synthesis algorithms.

## Evidence and replay

The preregistrations and follow-up triggers are in PLAN.md. Input is ../selection_native/native.json.gz; SHA-256, host and compiler are in summary.json. Each compressed result contains per-draft circuits and counters keyed by target and proposal. rows.json.gz also contains the complete five-wire edit trajectories. The table is deterministic. Timing is hardware-dependent.

Run from this directory with Python 3, C++17, and the original project's Python dependencies.

```sh
python3 run.py
python3 reverse.py
python3 reverse.py --repeat
c++ -std=c++17 -O3 validate.cpp -o /tmp/rrl-bound-check
/tmp/rrl-bound-check
python3 six.py
python3 six.py --deep
python3 six.py --deep --swap
python3 six.py --deep --after-reverse
```

## Comparison with the published LMC lower bound

Bu, Fan and Joo's LMC bound is stronger overall than missing-control alone. We transcribed Theorem 5.3 and exhaustively compared both with BFS on all 20,160 four-wire maps. We did not locate an author implementation. The theorem's transpose-strengthened form matched 13,684 optima (67.88%). Using one orientation for the middle-gate term reproduced every cell of the authors' Figure XI, including 13,648 exact bounds (67.70%). These two versions differ on 36 five-gate maps. This diagnoses how to reproduce the table without making assumptions about the authors' code. [Minimum Synthesis Cost of CNOT Circuits](https://arxiv.org/pdf/2408.07898)

The pointwise maximum of missing-control and LMC matched **15,844 optima (78.59%)** under either version. Against the stronger, literal theorem, missing-control was strictly higher on 2,256 maps and lower on 5,784. It certified 2,160 optima that LMC missed. For example, using row bitmasks [1, 6, 5, 11], LMC gives 3, missing-control gives 4, and BFS proves 4. Run `python3 published.py` to reproduce the full comparisons. This establishes complementary certificates for four wires. The next comparison measures the runtime consequence against LMC on the same real six-wire searches.

### Does combining the bounds help a working compiler?

All solvers saw the same 773 drafts, tested the same windows, returned exactly the same gate sequences as the registered radius-eight corpus and agreed with each target on all 256 inputs. We implemented the literal LMC theorem in C++ with bitpacked support graphs and binary elimination. The four-wire C++ verification independently matches the Python enumeration's exact counts. All arms first test the inexpensive changed-wire bound. In the combined arm the missing-control test can prune a search node before the solver pays for the LMC test.

| Bound, after shared cheap test | Search nodes | Expensive LMC evaluations | BFS hash lookups | Native seconds, forward / reversed arm order |
|---|---:|---:|---:|---:|
| Missing-control | 2,159,676 | 0 | 4,733 | 0.092 / 0.070 |
| LMC | 4,548,646 | 1,883,360 | 29,144 | 0.311 / 0.313 |
| Missing-control then LMC | 1,024,045 | 65,141 | 2,081 | 0.058 / 0.058 |
| LMC, per-draft cache | 4,548,646 | 1,409,495 | 29,144 | 0.299 / 0.294 |
| Missing-control then LMC, per-draft cache | 1,024,045 | 50,416 | 2,081 | 0.057 / 0.057 |

Against cached LMC, the combined search took about one-fifth the native time and reduced independently measured end-to-end time from 0.342–0.346 s to 0.085–0.086 s. Here LMC by itself certifies more global four-wire optima, yet missing-control is better at excluding the six-wire states encountered by this local compiler. The bounds together work best. These timings concern the C++ implementation and frozen proposal distribution measured here. No comparison to a tuned external synthesis package was performed.

Run `python3 benchmark_lmc.py` for paired timings, pointwise equality against the saved corpus, and full circuit verification. Per-draft counters live in `benchmark_lmc.json.gz`. The cache resets once per draft and is shared across all windows in that draft.
