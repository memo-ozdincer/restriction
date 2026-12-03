# Moonshot optimization: actual record-directed sorting and exact rational tensor barriers

2026-12-03. **No record improvement found.** We obtained independently checked local exclusion certificates for the actual published 28-channel depth-13 sorting network, and broadened the exact single-flip/rank census to 552 published rational rank-48 matrix multiplication seeds. Both experiments eliminate simple avenues rather than claiming a new RL method. No GPU or cluster job; local CPU only. All protocols registered in PLAN.md before respective compute.

## 1. Actual 28-channel depth13 record

Primary [paper](https://arxiv.org/abs/2511.04107), [author code/data](https://github.com/wcgbg/sorting-network-n28d13), Git revision `41950ab137671c6573b6e65a00ba2e52c159fea8`, pinned source checkout /tmp/moonshot-sort28. The actual 28-channel network has 13 layers and159 comparators. The author's procedure stacks 12/16-channel prefixes, greedily extends and uses SAT to find seven remaining layers, with reflection symmetry. We ask a harder *local* question: keeping some actual layers fixed, permit every possible matching, **no reflection constraint**, and shorten one layer. The answer is not inferred from NP-hardness, but checked on actual native residual constraints.

Independent C++ verifier evaluated all **268,435,456** binary rows via 64-bit bitplane arithmetic in ~0.417s; exact Boolean zero-one principle establishes sorting on every linearly ordered input. Independent scalar min/max Python replay tested every candidate on every preceding counterexample and checked all newly generated failures. 32 candidate networks, 3,744 previous-row checks, 2,048 failing counterexamples, all as expected. A deliberately redundant 3-wire 4-layer network shortened to3 in the preplanned positive smoke. Comparator legality independently checked (each layer matching, distinct wires, ascending direction). No process reward, no model train, no arbitrary external source beyond standard installed SAT solver and proof checker.

The SAT formula gives every wire exactly one idle or chosen incident comparator per unknown layer using cardinality encoding; every selected comparator implies exact bitwise AND/OR outputs, every idle implies identity, and fixed context comparators exact too. Each constraint refers to actual original input and its native prefix image. Distinct prefix images deduplicate because compare-exchanges preserve Hamming weight and sorted target depends only on weight. CEGIS uses conservative finite *subset* of actual original inputs; if subset impossible, universal network impossible inside fixed context. A satisfying candidate is accepted only by full exhaustive verifier. No assumed necessary last-layer structure or seeded reference suffix in unknown layers.

### Seven local window certificates, four unresolved

All 11 contiguous windows of three original layers were allowed any two comparator matching layers, with outside prefix and suffix fixed. Initial cap10k conflicts/candidate. Seven UNSAT, four conflict-limited; a single registered continuation of these four at100k conflicts, retaining exact old CEGIS rows, remained unresolved. The following window indices are zero-based.

| First layer of replaced three | Final status | Distinct native prefix-image constraints | Candidates generating counterexamples (initial + continuation) |
|---:|---|---:|---:|
|0|unresolved conflict cap|355|5|
|1|independent certified UNSAT|99|1|
|2|unresolved conflict cap|167|3|
|3|unresolved conflict cap|186|4|
|4|unresolved conflict cap|184|5|
|5|independent certified UNSAT|116|4|
|6|independent certified UNSAT|86|3|
|7|independent certified UNSAT|50|1|
|8|independent certified UNSAT|52|1|
|9|independent certified UNSAT|51|1|
|10|independent certified UNSAT|29|0|

Every seven initial UNSAT was also solved independently by Glucose4. DRAT-trim [upstream](https://github.com/marijnheule/drat-trim) checked all seven proof logs against full final CNF. Two CaDiCaL incremental proof logs (windows5,6) **failed** standalone DRAT verification despite two independent solver UNSAT statuses. Re-generated fresh nonincremental Glucose proofs over same final CNFs; both accepted. Preserve failed proof outputs and fresh logs; do not quietly treat failing proof as certified. Proof checker pin `2e3b2dc0ecf938addbd779d42877b6ed69d9a985`. Full raw candidate rows, solver status and accounting in evidence/.

### Stronger certificate: actual prefix-eight cannot complete in four more layers

Late window obstruction motivated two separate direct record-break attempts, each widening the allowed replacement rather than just adding redundant seeds:

| Fixed original prefix | Unrestricted alternative suffix | CEGIS candidates rejected | Distinct prefix images | Independent DRAT result |
|---:|---:|---:|---:|---|
|first9|3 layers (replace final4)|1|49|VERIFIED |
|first8|4 layers (replace final5)|3|85|VERIFIED |

First9 exact minimum residual depth4 because original four-layer suffix is known valid and arbitrary three-layer suffix is UNSAT. **First8 exact minimum residual depth5** for same reason. Consequently, a depth12 network cannot preserve all first8 layers of the published network; it must change earlier than that. This is not a universal depth12 lower bound, not minimal distance in individual comparator replacements, and not novelty claim about sorting SAT. It is a constructive exclusion for a particular actual high-quality prefix, with verifiable finite certificate.

Most stringent actual candidate history: each of the three four-layer suffix candidates was SAT on all imposed examples but wrong on real original Boolean rows. For example, input55 (five set bits, wire0 least significant), native image after first8 =255852544. Candidate0 leaves that image unchanged; correct sorted output260046848. Candidate2's new failing row175904031 enters the exact first8 residual268380672 and emits268423168 instead of268427264. These are distinct native states with all actual comparator costs and legal matchings, not fabricated random noise. Actual candidate arrays and 64 counterexamples per search attempt archived; independent replay in candidate_replay.json. We do not infer where neural policy would spend gradients because no policy was trained.

Fixed8 final CNF 803,992 clauses; DRAT-trim accepted, 63,339 clauses in core, 38,247 lemmas in core and 245,822 resolution steps. Fixed9 final CNF351,176 clauses; DRAT-trim accepted. Both compressed CNFs and actual proofs (~9MB) stored in evidence/suffix{4to3,5to4}/, can be independently decompressed and checked. Remaining raw CNFs, proof logs and counterexample files are local only in `runs/moonshot-sorting-repair-20261203/` (ignored by Git), SHA/size inventory evidence/raw_inventory.json. All scripts and compact individual evidence tracked. No claim that inventory duplicates raw local data.

**Decision: cut immediate local suffix repair as record-breaking mechanism.** Four early 3→2 windows not proven impossible; an unrestricted depth12 construction remains open, but not pursued computationally in this bounded diagnostic. The classical method already provides strong exact local evidence; merely handing a later residual to an RL agent won't overcome this particular impossibility. If a future research program pursues sorting, it must display genuinely different earlier prefix structure or a distinct legal full-network transformation and independently certify the final construction, rather than promising relaxed suffix competence.

## 2. Rational matrix multiplication: exact D(2) and alternative seed obstruction

Primary [Agarwal Sept2026](https://arxiv.org/abs/2609.13596), [frozen proof bundle](https://doi.org/10.5281/zenodo.22684265), SHA256 e3663c16a2fd2b17bd9df9eab295e63330b75c90ea8fab9bca4584bbac915e88 verified archive, local /tmp/moonshot-rigidity.zip, 30.7MB. Read only JSON factors in nested archive; no arbitrary pickled source or upstream code executed. Exact independent sparse rational tensor expansion of all 48 summands equals 64-coefficient target traced matrix multiplication tensor (output factor transposed). Use full rational arithmetic, not a numeric approximate fit. The specific 12-term equal-length replacement support [4,9,12,17,19,22,25,28,32,34,35,40] was exactly verified as same sub-tensor and resulting full48 as correct tensor. Both compact source factor datasets tracked with original exact hashes (tensor_audit.json).

The basic flip graph operation requires at least one pair of rank-one summands sharing a projectively proportional factor in one of three modes. Exact rational normalized factor census:

| Decomposition | Terms | Eligible basic shared-factor pairs | Pair merge candidates (≥2 shared factors) |
|---|---:|---:|---:|
|D(2)|48|0|0|
|D(2) after published 12-term replacement|48|0|0|
|Strassen2×2 control|7|0|0|
|Recursive Strassen4×4 control|49|0|0|

Thus no **single basic flip** starts from any of these four; does not distinguish D2 from Strassen. No conclusion on plus moves, generalized multi-term rewrites or nonlinear continuous changes. Agarwal proves a genuine stronger theorem for original D(2): any shorter complex decomposition differs in at least 13 complete summands (up to projective factors). This theorem is upstream, **not independently reproduced in full** here. We verified the concrete exact factors and equal-length witness only.

### Important cull: much stronger contemporary campaign already explored this

[Cloudroom actual author repository](https://github.com/matyasstoch/cloudroom-math), pinned c1afe73b1f6dc3175c702c72a7dffe36a9588ddb. Their fourth [technical manuscript](https://github.com/matyasstoch/cloudroom-math/tree/main/manuscripts/004-4x4x4-rank47-negative-results) and [campaign summary](https://github.com/matyasstoch/cloudroom-math/blob/main/research_summaries/004-rank-47-phase.md) document 45 million flips, about 30,000 calibrated numerical starts, exact structured SAT and algebraic attempts, no characteristic-zero rank47. They explicitly caution no proof modern flip graph cannot reach48 from arbitrary starts. Plus transitions near original48 empirically undone within one to three flips; this is their observation, not our actual independent trajectory reproduction. They reproduced and extended Agarwal's shear family, exact 151-dimensional tangent space at DPS48 and 636 alternate exact48 seeds spanning three deformation families, with 552 rational and 84 over Q(i). Their symbolic theorem establishes paired-product rank48 across the entire shear curve; our finite census below includes their other two families too.

### Outcome-driven independent exact seed census

We checked all 552 rational seeds in their public tar.xz, SHA256 e88bfc0d1a6176552c99f07b530053db1e4d11a31b71ecf28660882be1317ff3, no arbitrary source execution. Every one expanded exactly to the64 coefficient traced tensor. All 552 are distinct author-provided terms up to factor scaling/order per manifest; **not 552 independent isotropy classes**. Q(i) seeds excluded as outside rational audit. All three paired-product 256×48 matrices computed over Q; exact modular Gaussian elimination full48 with nonzero denominator modulo one of fixed primes1009,1013,1019 certifies full column rank over Q (rank mod p lower bound for Q); fallback exact rational elimination if needed. Raw per-seed certificate ranks and modular details tracked.

| Source exact alternate rational family | Count | Basic shared-factor flips possible | All 3 paired-product matrices full rank48 |
|---|---:|---:|---:|
|shear|168|0|168|
|section|96|0|96|
|next0|288|0|288|
|Total|552|0|552|

Therefore none of these sophisticated exact rank48 seed points has a simple one-flip or paired-product linear-dependence regrouping route to rank47. This is a finite structural obstruction, not a rank lower bound for the tensor, not absence of plus/multiflip paths, not proof no 47 exists. Native arithmetic field is Q, not characteristic2 where 47 is already known. The broad campaign suggests a much more global change is required and generic "exposure to more of flip space" is not an original intervention.

**Decision: cut basic flip and simple regrouping seed-exposure directions.** Continued brute force against this exact 48→47 problem without genuinely new mathematical proposal is not justified. Retain the raw 12-term replacement artifact and certified isolation as a natural example of computational multi-change barrier. This could inspire a future diagnostic for representations, but it does not establish that our RL approach can access a route where classical algebra cannot.

## Reproduction

Local Mac clang++ -O3 -std=c++17 with verify_network.cpp; /tmp/moonshot-sat-venv Python3.12.2, python-sat1.9.dev25, NumPy2.5.5. Exact original source clone paths and pinned revisions listed above; independent proof checker C source compiled clang -O2. Commands: compile verify_network.cpp in this directory to verify_network; `python sorting_repair.py --smoke` and `python sorting_repair.py`; for w0..10 `python sorting_repair.py --window w`; four unresolved windows `python sorting_continue.py w`; `python sorting_suffix.py` and `python sorting_suffix5to4.py`; check proof output using DRAT-trim; fresh proof required for windows05/06 (`python reproof.py <windowdir>`). Final pivotal proof files shipped gzipped and can be decompressed anywhere and checked directly. Tensor commands `python3 tensor_audit.py`, `python3 tensor_seeds.py`, `python3 tensor_pair_rank.py`, require pinned downloaded data only. Exact source files and factor datasets tracked. `replay_candidates.py` independently checks compact raw candidate histories without SAT dependencies. No scheduler submissions made. No new policy training, no result claims based on aggregates alone.
