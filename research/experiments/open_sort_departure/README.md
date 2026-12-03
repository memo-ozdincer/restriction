# Which deleted comparator must a widening reconstruct?

Fix the 152-gate 27-wire sorting circuit obtained by pinning and pruning Wang’s 28-wire circuit. Retain every comparator at its original layer, insert a new wire at any one of 28 ranks, and let the constructor add standard comparators between *any* idle wires in any layer. Several disjoint additions in one layer are legal. We measured the exact augmentation cost across this search space.

| Allowed additions | Minimum | Best final cost |
| --- | ---: | ---: |
| Contacts with the fresh wire only (previous study) | 8 | 160 |
| Arbitrary idle-wire comparators | 7 | 159 |
| Same arbitrary comparators, forbidding the inherited redundant comparator at its precise original layer | 8 | 160 |

Each seven-addition sorter in this fixed-schedule family must contain the specific comparison (0,4) on the old wires in the seventh layer (one-based layer, zero-based wires before insertion). This comparator never swaps on any of the 134,217,728 inputs at width 27. It must become active on at least one input of every seven-addition sorter at width 28. Otherwise its removal would yield a six-addition sorter. The old seven-addition witness simply rebuilds the gate and the original six contacts. The eight-contact witness avoids it. [Original constructions and all-input verifier](../departure_sort_construct/README.md) · [Published starting circuit](https://arxiv.org/abs/2511.04107)

Two independent encodings excluded six additions for every rank, and seven additions while the inherited comparator was forbidden, also for every rank. The discovery encoding imposed necessary forward/backward connectivity. The independent encoding used only truth-table behavior, per-wire matching constraints and a gate-count bound. DRAT-trim accepted all 56 latter UNSAT proofs. The input lists, solver histories, regenerable proof hashes and actual rank-zero proofs are archived. At rank zero, eight original 28-bit input words already force that comparator under the seven-addition budget. Removing *any one* admits an explicit alternative sorting all seven remaining inputs. Width-limited design and the frozen schedule matter. Retiming old comparators or allowing new depth defines a different search space. SAT-based sorting-network search, artificial insertion of redundant gates for normalization, and input permutation/untangling are established methods. [Verification manifest](proofs.json) · [Eight-input witness and alternatives](minimal_rank0.json) · [Previous saturation work](https://arxiv.org/abs/1507.01428)

## Constructive record attempts

1. Fix one of the 90 other width-27-inert comparator placements. The previously untested 24 ranks for each placement all excluded a 158-gate sorting network with only fresh-wire contacts. This closes all 2,160 remaining cases for the earlier class, which is also subsumed by the stronger six-addition result. [Results](census.jsonl.gz)
2. Remove any one of the original 152 gates from its scheduled layer, fix the other 151, allow up to seven arbitrary extra comparators anywhere and try every rank. All 4,256 choices were UNSAT in the first encoding (2,014,019 conflicts). A 158-gate depth-13 sorter extending this particular placed skeleton would have to replace or relocate at least two of its original gates, at every insertion rank. This is a local construction bound. [Every attempt and counterexample](delete.jsonl.gz)
3. Apply each of the 351 input transpositions to the 27-wire circuit and untangle all downstream comparator orientations. Including identity, these give 329 distinct labeled schedules. Each was verified as a 27-wire sorter. The first 32 nonidentity layouts ordered by a prespecified SHA-256 ranking and the identity, at all 28 ranks, ruled out a 158-gate construction in all 924 tested templates. Remaining frames are untested. [Frame inventory](frames.json) · [Results](frame_panel.jsonl.gz)

Every one-deletion exclusion was separately verified via an independent Glucose encoding using *only* explicit input-output behavior. For 4,231 templates the discovery input set sufficed. For 25 templates an independent solver could satisfy those examples without sorting all 28-bit words. Twenty-nine extra counterexamples made all 25 independently unsatisfiable. [Independent trials](delete_audit.jsonl.gz) · [Additional inputs](augmented_inputs.json)

## Can the approach improve a published construction?

We fetched Dobbelaere’s maintained table and selected every adjacent width pair with an identical listed depth and smaller width from 16 through 31. The 24 pairs specify an actual Pareto target of one fewer comparator at that depth. Use the published smaller network as the fixed core and synthesize any additional gates on any available old or new wires. The larger design and its gates do not enter the synthesis. Among 577 rank-specific targets, 516 were UNSAT, 61 hit the conflict or iteration cap, and none yielded a record. Sixteen of the 24 fixed-core targets were excluded at every rank within the specified augmentation family. Eight width/depth targets retain at least one unresolved rank. These results permit other starting networks, retimings, deletions and larger search budgets. [Actual source cores and table snapshot digest](frontiers.json) · [Raw proposals and counterexamples](front_record.json.gz) · [Maintained frontier](https://bertdobbelaere.github.io/sorting_networks.html)

As a positive control we relaxed the budget by exactly one on the 16 targets excluded at every rank. Among their 379 ranks we found two sorters, 367 UNSAT results and ten unresolved cases.

| Published smaller core | Recovered at the next width | Independent input checks | Interpretation |
|---|---|---:|---|
| 23 wires, 115 gates, depth 13 | 24 wires, 120 gates, depth 13 | 16,777,216 | Five layers differ from the tabulated larger network, counting gate sets within their layers. |
| 31 wires, 180 gates, depth 14 | 32 wires, 185 gates, depth 14 | 4,294,967,296 | Every layer exactly matches the tabulated larger circuit. |

The maintained table explicitly identifies **both** smaller cores as reductions of their respective larger, record-size parents. These successes are reconstruction controls. There is no evidence in this sweep of discovering a new Pareto point from an independently constructed smaller network. [Recovered designs and exhaustive bitplane verification](matches.json) · [Matching-cost statuses](front_match.json.gz) · [Table’s 23-wire provenance](https://bertdobbelaere.github.io/sorting_networks.html#N23L115D13) · [Table’s 31-wire provenance](https://bertdobbelaere.github.io/sorting_networks.html#N31L180D14)

## Reproduction

All programs run locally on Apple arm64 CPU. Python 3.12, python-sat 1.9.dev25, CaDiCaL 1.9.5 and Glucose4 for synthesis and verification, clang++ C++17 for independent exhaustive replay. DRAT-trim revision 2e3b2dc0ecf938addbd779d42877b6ed69d9a985 verified the 56 base bounds. Representative rank-zero CNF and DRAT streams are included for both capacities; all 56 hashes are in proofs.json, and audit.py regenerates each proof. SSH batch authentication to Trillium CPU failed. Inputs, bounded searches, negatives and exact witnesses are archived. No learned policy or training run enters this experiment.

From this directory, run rank_census.py, augment.py, relax.py, audit.py, certify_deletion.py, complete_audit.py, minimal.py and frames.py. Set DRAT_TRIM to a built executable. For the public benchmark use the supplied catalog or run catalog.py to refetch the table. Run front_search.py followed by check_matches.py. The latter compiles the project's exhaustive verifier with its supported width extended from 28 to 32. Previous-stage source paths used for reusable network encodings, the 28-wire circuit and pruned core are relative to this directory. [Registrations and resource bounds](PLAN.md)
