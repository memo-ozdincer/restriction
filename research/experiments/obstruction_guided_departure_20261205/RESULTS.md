# Coordinated exact departures — positive access signal, no dominant learned solver
2026-12-05. Four related experiments, independently registered in PLAN.md. Local CPU, Apple arm64, Python3/NumPy/SciPy (all data small; no allocated cluster time necessary; Trillium CPU association verified def-zhijing and queue empty). These are benign constant-weight mathematical set packings and sorting networks. No open-record claim. The tested incumbent roots are deliberately suboptimal; exact better witnesses are independently verified. Pair/ranking and learned selector may improve *which release sets are found*, but cannot be promoted as a 10x end-to-end solver win.

## Packing: exact three-release neighborhoods
Words are triples of n points, intersection at most 1 (constant weight 3, distance ≥4). Independently generate a complete Steiner triple system for each n (cyclic difference-set construction or F2^4, n15). Greedy maximal seeds are improved by exact one-for-two repairs to closure; all roots retain a strict feasible improvement relative to the STS. Thus each new root is certified that no addition or one-release/one-net-growth move exists. Candidate blocker masks are exact, including original words. For any fixed released triple R, the exact repair enumerates every mutually compatible four-word subset whose blockers lie in R. No hidden known STS label is used for proposal selection. We compare 64 exact attempts, with the same finisher and identical cardinality.

| n | uniform random hits | availability LNS | compatible pair blocker union | weighted adaptive LNS |
|---:|---:|---:|---:|---:|
|13|14/24|24/24|24/24|16/24|
|15|12/24|23/24|23/24|16/24|
|19 (heldout)|10/24|24/24|24/24|19/24|

For n19, mean exact repair calls (failures capped at 64): 49.67 / 3.875 / **1.417** / 36.42 respectively. Mean exact search nodes: 165 / 54.92 / **17.79** / 159.13. Pair ranking identifies co-obligations that matter even if availability alone is insufficient. But mean charged local time 2.53 / 32.30 / **86.32** / 1,189.84 ms: the more expensive all-pairs/all-mask scoring loses wall time badly. Root initialization shared rather than charged into each arm. Preprocessing counts and per-arm logs separate scoring from repair. Some common Python object construction and sorting overhead are not separately timed, so no total exact-system runtime claim. This is a finite-neighborhood oracle, not a learned policy, not global solver superiority.

## Sampling obligations instead of ranking every release
Motivated by full-scoring overhead, independently register on-demand proposals with fresh roots n19,n25 (unseen larger n25), same exact finish and k3. Draw random release, random single candidate then release all its exact blockers and pad, or two compatible candidates sharing ≤3 blockers then pad; rank sampled pairs in a fourth comparator. All proposals including invalid pairs and duplicates charged. Cap4096 draws and 64 unique repair calls, pair-rank presample512.

| n | uniform hits | single-blocker hits | pair-blocker hits | pair512-ranked hits |
|---:|---:|---:|---:|---:|
|19|9/24|13/24|13/24|4/24|
|25|2/24|**11/24**|9/24|2/24|

n25 mean charged times 8.70 / 8.82 / 9.91 / 8.55 ms. Single-blocker release has meaningful improvement in fixed-budget hits at near-identical measured compute, but not a 10× wall win. Pair sampler wastes 3,177 mean raw draws (vs single49.42). Pair ranking can fail by insufficient viable proposals. Singles n25 mean 48.96 repairs vs uniform60.79, but 198.79 nodes vs uniform163.21: larger local candidate pools increase repair expense. This is useful evidence that a structural release mechanism yields more productive exact calls, but a cheap classical rule captures much of the effect. Raw proposals and actual first witnesses preserved. Strong modern tuned tabu/ejection/direct SAT not compared here; those are required before claiming overall state-of-art.

## Learned selector (same bank, independent n19 and n25 roots)
Use 6,144 exact repair labels from only n13/15 (218 positive), train logistic selector on fixed features (new legal words, pair compatibility, blocker multiplicities, released overlap, compatibility degrees). Independent n19 and n25 banks of 128 distinct masks with uniform/single/pair mixture, compare same bank order (not pure uniform original release), availability, pair-count and learned ranking. Every arm uses same verifier/finisher with 64 attempted masks. Training elapsed ~1.04s; shared feature extraction is charged as common cost for all ranked arms, not specialized minimal per-heuristic implementation.

| n | bank order | availability | pair count | learned |
|---:|---:|---:|---:|---:|
|19|15/24,36.21|15/24,26.08|15/24,25.21|15/24,24.79|
|25|10/24,50.79|13/24,31.92|13/24,30.58|13/24,30.21|

Values hit count, mean repair attempts including failures. No meaningful learned advantage over pair heuristic and no strict fixed-budget win; learned ranker preserves roughly the classical signal, but candidate bank constrains accessibility. n25 mean charged time learned32ms vs bank-order29ms; no 10× result. Next hypothesis if desired is learn *generation*, not only ranking a frozen candidate bank, and compare to the cheap exact single-blocker sampler. Do not assert this experiment rejects coordinated barrier crossing broadly.

## Sorting network transfer (different actual objective)
Published n13 45-gate and n14 51-gate sorters extracted from author-maintained table, archived network and page digest. The 8 roots per width are synthetic known-suboptimal constructions: random prefix of 2n comparators followed by smaller published sorter, then prune individual gates by exhaustive binary verification until no single deletion can sort. This is not a de novo independent record search. For every pair deletion exact repair enumerates every possible insertion position and comparator pair, using exact failure-bank filtering before full 2^n verification. Compare 24 release pairs, fixed completion solver, random vs adjacent-near gate order vs failed-input overlap of singleton deletion. This tests a smaller two-for-one departure family, not a proof about k≥3.

| width | random hits | nearby hits | obstruction overlap hits |
|---|---:|---:|---:|
|13|2/8|**6/8**|1/8|
|14|1/8|**4/8**|2/8|

Nearby heuristic is a strong elementary rival; overlap-selected obstruction performs poorly. Means charged local times n13 136/80/146ms, n14 256/194/234ms. This is an actual negative cross-domain transfer of the proposed obstruction summary, not a refutation of all structural departures. No record improved.

## Independent audit
audit.py uses explicit pair-owner dictionary rather than integer-mask conflict tests to independently prove every recorded packing root has no free or one-release growth, and checks all successful witness set pair uniqueness/distance and preserved nonreleased words. Sorting verifier independently uses NumPy full scalar Boolean vectors, checks published reference, all incumbent roots, every singleton deletion, and every positive witness. See audit.json. No UNSAT claim beyond exact local scopes. No experimental field is dropped; the strict 10× end-to-end advancement gate failed, but structure-conditioned sampling and exact co-obligation repair remain useful discoveries. No GPU use or new 159→160 record attempt. Priority next experiments would compare actual strong tuned ejection-chain/direct SAT baselines, larger release budgets, and learn proposal generation from blocked transitions with controlled structure.

## Replay
python3 run.py --n {13,15,19} --roots 24 (one n at a time); python3 online.py --n {19,25} --roots 24; python3 learn.py; python3 sort.py --n {13,14} --roots 8; python3 audit.py. All seed formulas are in source; actual roots, verified responses, exact repair node counts and timing preserved. No separate weights file needed (learned.json contains weights/normalizer). Source metadata archived in sort_references.json; reference source https://bertdobbelaere.github.io/sorting_networks.html (retrieved 2026-12-05). Historical 159-word obstruction not duplicated. Compact evidence only.
