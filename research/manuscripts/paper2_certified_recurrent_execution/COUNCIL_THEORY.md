# Council lane — common certificate semantics, separations and completeness

2026-12-05. Theory/synthesis note, not a run registration or new checked numerical result. Evidence identifiers refer to [FINDINGS.md](FINDINGS.md). The general lemmas below have elementary mathematical proofs under explicit assumptions; neither has yet been formalized in Lean or subjected to an independent proof audit. Novelty against the prior-art literature is not asserted.

## Recommendation: a paper about implementation state, not neural stability

A correct answer is an observation of a computational state, not necessarily a sufficient description of that state. Learned implementations can retain history that the specification does not need. They can also maintain a correct answer and compute with it through several disjoint latent phases. The key challenge is discovering the distinctions in the learned implementation that a correctness proof must preserve.

The strongest evidence is two orthogonal separations on the actual adders:

1. **Proof expressivity (P2-07):** a fixed type of abstraction is inadequate even when the learned implementation really is correct on the certified language. A refined abstraction proves it. This shows a problem with the verifier, not with the weights.
2. **Computational semantics (P2-08):** a mathematically irrelevant input edit changes permanent native correctness. The original theorem is false on the frozen model. No sound abstraction can certify unrestricted correctness there.

Do not treat either as an argument that continuous representations are intrinsically bad, that minimal symbolic state is the correct design for every task, or that all verification approaches fail. The pair is powerful precisely because the diagnosis differs.

## 1. General certificate language — proposed presentation, with an elementary soundness lemma

**Concrete semantics.** For each admissible input structure \(G\in\mathcal L\), fixed frozen parameters, a specified native initialization set \(I_G\), and a transition relation \(F_G\) encompassing the stated disturbance and schedule, let \(x_{t+1}\in F_G(x_t)\). Define target output \(s_G\), decoder \(D_G\), and a deadline \(T(G)\). The desired statement is

\[
\forall G\in\mathcal L,\ \forall x_0\in I_G,\ \forall \text{ legal trajectories},\ \forall t\ge T(G):\quad D_G(x_t)=s_G.
\]

A certificate is *not* simply a collection of local boxes. It also contains finite schemas describing **where and when** each region applies to a concrete configuration. Use a family of ghost-state assignments \(a_t\) that label graph nodes, time phases, grammar positions, spatial windows, or causal cones, with semantic targets; these labels are proof state, not required to exist in the neural model. Let \(R_G(a_t)\) denote the set of global states satisfying every applicable local-region constraint. Relative proof obligations:

- **Domain coverage:** every admissible structure and initialized state has a valid ghost assignment.
- **Initialization:** the concrete native state belongs to the assigned region.
- **Consecution:** every transition allowed by the model and disturbance maps an assigned region into an allowed successor assignment and its region, wherever the proof uses that transition. A local inclusion is sound only if its input window is fully covered by the hypotheses of the global assignment.
- **Progress:** each allowed abstract evolution meets a proved deadline at which the assignment is marked solved. This can be a deterministic semantic depth/time relation, a causal rank, a uniform transient horizon, or a well-founded resource argument. Existence of *one* successful abstract path does not imply all concrete trajectories finish.
- **Readout:** solved assignments imply the correct required readouts; strict margins distinguish ties from correctness when appropriate.
- **Persistence:** once solved, necessary later assignments remain solved and preserve the readout, including every intermediate phase of a macro-step.
- **Numerical validity:** the inequalities cover precisely the frozen map and allowed errors. For exact-real verification, floating estimates may propose regions but cannot justify any obligation.

**Soundness lemma (elementary).** If the universally quantified initialization/consecution/coverage obligations hold, an induction on time associates every legal concrete execution with a legal assignment sequence respecting its regions. The progress and readout obligations imply correctness at the deadline; persistence gives the universal later-time claim. When an obligation instead certifies an invariant wrong readout and establishes reachable native entry, the same argument proves permanent failure. This is relative soundness: checking the local schematic instantiations, coverage, and progress can require a new mathematical argument for each architecture. The lemma alone is not a novelty claim.

**Macro-step variant.** For return period \(K\), establish a sound enclosure of every intermediate map \(F_G^i, 1\le i<K\), and return at \(K\) to the same region or the next region in a certified finite cycle. Readout must hold in all intermediate enclosures. Additive disturbances enter every substep, not merely endpoints. If a neighborhood is conditional, it proves persistence from that neighborhood, not native entry.

**Two proof objects:** (a) the exact finite numerical obligations and checker; (b) an architectural lifting argument mapping every concrete domain element and causal window to those obligations. A passing checker of (a) without coverage in (b) does not imply unbounded correctness.

### Instantiation map

| Evidence | Ghost index / geometry | Initialization/progress | Persistence/lifting |
|---|---|---|---|
| P2-01/02 NAND | Leaf/gate semantic labels, depth, axis boxes | bounded starts; depth induction gives deadline | arbitrary fanout/repeated operands covered by independent child-region combinations |
| P2-05 homogeneous adder | tag/carry and slanted phase \(p=t-j\) | native zero and phase trace; linear depth-time deadline | spatial and temporal induction under matching tag/context |
| P2-06 M2 adder | finite suffix automaton including true carry; edge-specific time tubes | word coverage and 48-tick tubes | every grammar edge must close stationary boxes |
| P2-07 | exactly nested C(Q) classes, including independent Cartesian predecessor/self inputs | identical initialization, deadline, grammar, disturbance | mandatory inner hull excludes all candidates in coarse class, fine graph proof closes |
| P2-09 | tiled centers, masked multistep affine enclosure | finite width8/161 native entry; arbitrary L conditional | finite dependency cones lift tiled persistence, not full native entry |
| P2-10 | homogeneous bulk plus distance-weighted localized boundary region | exact halfline native entry; finite-L cone correspondence | wrong region persists; directional lower bound until opposite boundary arrives |
| P2-11 | periodic input and multistep phase neighborhoods | native entry48 for prefix family | repeated local finite interval-Jacobian obligations |
| P2-12 | bulk + finite boundary prefix + slanted phase + tiled settled region | exact native bulk and boundary, all-zero first-reset language; linear bound | finite row-class proof, phase closure, macro-step return; clean dynamics |
| P2-13 | native prefix and wrong invariant | entry12 on specific prefix | causal lifting to every right extension |
| P2-14 | proof-carrying execution schedule | only freeze nodes once certified eligibility has been established | separate legality proof for altered schedule and downstream dependencies |

The same framework admits semantics such as topology-dependent output and memory-growing programs, but lifting such programs has yet to be demonstrated.

## 2. Separation: precise theorem and negative evidence

P2-07 ([source](../../experiments/paper2_abstraction_separation_20261205/RESULTS.md)) is already a genuine expressive separation. Define C(Q) as the exact time-indexed axis-box/edge-tube class in the source. Refinement Q'→Q respects all grammar paths/edges; a coarse certificate lifts by copying regions, preserving universal independent-product inclusions. The exact positive Q' of 37 modes, 132 edges is a witness. For every coarse candidate Q of 13 modes, 44 edges, mandatory lower hulls must be contained in its proposed boxes; the witness corner violates strict readout (stream1 −18.0257 at tick48; stream2 +8.9302 at entry then −6.9279 after six mandated stationary closures). Consequently C(Q) cannot certify those four model/carry panels at the fixed language, deadline48 and eps1e−5. This even allows edge-specific self traces.

The mandatory-hull lemma is reusable: because the template is an axis box, every coordinate projection of a compulsory transition image must be contained, and its Cartesian hull becomes mandatory even if the corner is not jointly reachable. Inward rigorous rounding preserves a subset of the mandatory hull. A bad compulsory corner therefore proves **class impossibility**, not merely checker failure. Direct edge contraction alone is not required to generate this result.

P2-08 ([source](../../experiments/paper2_adder_geometry_20261205/RESULTS.md)) is deliberately separate. The switch at index232 changes one 10 to 01 with the true carries and final14 tags unchanged; t576 native prefix247 proof proves opposite final status under post-entry eps1e−5. This is a genuine refutation of unrestricted eventual correctness in stream2, and a witness to implementation sensitivity to spec-equivalent history. Do not claim a universal history-length lower bound from it: the model itself is wrong, so the full-language property is unprovable regardless of abstraction.

**Three-way diagnostic protocol:**

| Outcome | Required evidence | Consequence |
|---|---|---|
| REFUTED | Reachable concrete failure against the specified horizon/property; if eventual correctness is asserted, a finite late error is insufficient unless persistent failure is proved | change the model or property |
| CLASS-IMPOSSIBLE | bad forced abstract corner inside every member of a specified proof class, sound positive certificate in a different class when available | change abstraction |
| UNKNOWN | failure to close a particular proof or budget | refine proof or test native behavior |
| CERTIFIED | sound coverage, entry, progress, correctness, preservation and numerical checks | precise positive statement |

A robust implementation might admit a low-dimensional relational certificate even if it needs many history states for coordinate boxes. Conversely a long history may substitute for a better geometry. Establishing tradeoffs, not insisting on one total order of proof classes, is the next theory opportunity.

## 3. Proposed relative completeness lemma for finite-dimensional robust reachable systems

**New proposed mathematical direction, with self-contained elementary argument.** This is not a claim of original completeness theory, and not a theorem about all learned spatial computation.

Let Q be a finite graph of admissible modes, with continuous maps \(f_e\) on a compact neighborhood of all trajectories, indexed by edges \(e:q\to r\). Disturbance is an independent additive \(\ell_\infty\) ball per transition. Let \(R_q^+\) be the *closure* of states reachable in q from a specified initial set at budget \(\eta_+\). Assume all R are contained in a compact box, maps are continuous on a common compact neighborhood, and every relevant output inequality has uniform positive margin \(m\) on R in solved modes. The mode graph enforces the property phase (e.g. finite transient countdown, then solved) rather than assuming states are solved from time zero. Let \(0\le\eta<\eta_+\).

**Proposition (relative existence).** Under these assumptions, there exists a finite union of rational cubes per mode giving an inductive invariant at disturbance budget \(\eta\), containing the original initialization, and strictly correct readouts on solved modes.

*Argument.* Continuous maps on the compact neighborhood have a common uniform modulus \(\omega(\delta)\to0\). Choose rational grid side \(\delta\) small enough that every point in a grid cube is within sup-distance \(\delta\) of its intersection with R, \(\omega(\delta)<\eta_+-\eta\), and all readout inequalities stay strictly positive throughout the \(\delta\)-neighborhood of solved R. Let U_q be the union of all closed grid cubes intersecting \(R_q^+\). Every x in U_q has a nearby r in R_q. By continuity and closure of the reachable sets, \(f_e(r)+[-\eta_+,\eta_+]^d\subset R_{q'}^+\) for every appropriate edge. Hence for any e and legal smaller disturbance, \(f_e(x)+u\in R_{q'}^+\subset U_{q'}\), since it differs from \(f_e(r)\) by at most \(\omega(\delta)+\eta<\eta_+\). Readout and initialization follow by construction. Q is finite and R bounded, so finitely many cubes suffice. Indeed the image lies in an interior neighborhood of correct radius slack, allowing a strict inclusion check for exact boundary coverage in the finite-dimensional state space. ∎

For maps Lipschitz L and readout inequalities Lipschitz K, one may choose \(\delta\) below each of \((\eta_+-\eta)/L\), m/K, and the compact-neighborhood width. A crude bound on number of cells is \(|Q|(2+\lceil B/\delta\rceil)^d\) for a containing cube of side B. Zero-Lipschitz inequalities impose no bound when strict. Finite exact checking of the chosen unions still needs a sound evaluator, and the proof is **existential**, not an efficient discovery algorithm.

**Effective corollary (conditional on exact-enclosure access).** Add a computable convergent range-enclosure procedure for each map and output inequality on rational boxes, and a compact initial set with a convergent rational outer-cover procedure. Then exhaustive enumeration of finite rational grid unions and dovetailed dyadic subdivision of transition/readout/initialization obligations is a semi-decision procedure: whenever the stated strict-slack assumptions hold, it eventually finds and checks some certificate at the smaller budget. The key is strict slack, not mere inclusion. Every transition image lies at distance at least η₊−η−ω(δ)>0 from the complement of its successor union, and readout margins remain positive. Every reachable point lies in the interior of the union of all closed intersecting grid cubes (all cubes incident to a grid-face point intersect its R), so the compact initial set has positive distance from the complement. Uniformly convergent enclosure refinement therefore eventually proves all finitely many obligations. Enumerate every rational grid union in parallel with verification attempts, to avoid nontermination on earlier false candidates. This is an existence/termination result under known preconditions, **not** a practical polynomial algorithm, a decision procedure for arbitrary verification, or proof that robustness itself is decidable. In particular exact floating enclosures with nonvanishing numerical error need not satisfy the convergence assumption.

This lemma makes the research gap crisp: generic robust finite-dimensional systems may admit finite certificates by compactness and slack, but the naive construction is exponential in ambient dimension. Can learned implementations admit certificates scaling with **computational** complexity rather than ambient dimension? What happens to slack and mode complexity with width? Neither robustness for a fixed length nor compactness of per-node state gives a finite abstraction uniform over all widths. Independent predecessor boxes can include unachievable combinations, precisely P2-07's obstruction. Any compositional completeness theorem over unbounded spatial structures needs a uniform local interface/context hypothesis or a stronger global relational construction.

## 4. Candidate theoretical projects with decision-changing endpoints

These are proposed ideas, not authorized runs; derive specific preregistration before compute.

1. **Abstraction lattice with mandatory hulls.** Generalize forced lower-bound obstruction to fixed-normal template polyhedra: required support lower bounds along each permitted normal yield an obligatory polyhedron contained in every template-polyhedron certificate; calculate bad forced region via LP plus exact checks. Need exact image support lower bounds (witness points, not loose outer bounds), symbolic representation of template consistency, mandatory propagation and proof of inclusion. Compare histories and normals on *identical* M2 certificate problem. A positive coarse geometry would establish that state-geometry can substitute for history; negative certified class separation breeds a harder benchmark.
2. **Certified future-equivalence vs semantic equivalence.** Given concrete reachable regions A,B in the same semantic class, define equivalence relative to a declared set of legal continuations, intervention interface and readout horizons. Seek a finite safe quotient in which all continuations preserve spec correctness, then compare with minimal symbolic automata and the causal/native intervention diagnostics. Distinguish exact behavioral equivalence from finite-test empirical similarity. P2-08 already refutes equivalence for a remote history pair, P2-16 gives external/native empirical analogues. The ambition is a hierarchy of future tests sufficient for certification and a construction proving strict tradeoffs.
3. **A quantitative geometry/history lower bound family.** Build a robust local recurrence (explicit analytic witness, not claimed learned) where current semantic output is identical but latent phases require more than k history symbols for a specified box class while a compact relational polytope or union works; prove lower bound against all candidate regions, not just a finite search. Then ask whether actual learned weights instantiate the same mechanism. This is a theory/test separation, not evidence for arbitrary learned systems.
4. **Proof-directed refinement, not just adversarial training.** Given fixed spec, native traces and proof failures, produce either a reachable native violation (learned implementation defect) or a mandatory abstract violation (proof language defect); refine weights for the former only in a separately controlled experiment, refine abstraction for the latter. Native errors may be rare and long-range. The failed P2-12/13 one-region CEGAR fine-tuning means no presumption that repairing a wrong fixed region suffices to repair native behavior. In proof synthesis, use error provenance to choose mode split, new relational direction, altered schedule or larger certified progress. See [failed CEGAR controls](../../experiments/paper2_progressive_transformer_20261205/RESULTS.md). This separation of counterexample types is useful infrastructure even if generic CEGAR itself is well established.
5. **Operation-level composition and growing space.** Define local proof contract for each *interface* including admissible input representation, entry budget, legal phases, return relation and information passed to successors. Composing validated contracts plus global progress can certify stack/streaming algorithms or an interpreter across workspace size. Merely having correct decoders for every primitive is insufficient (P2-16). A meaningful holdout test is a learned primitive reused under new legal continuations, not another larger circuit on the same externally supplied DAG. An extracted symbolic simulator must have a checked refinement relation to the learned recurrence; approximate clustering is not a proof.

## 5. Proposed manuscript v2

Working title: **History-Aware Certificates for Learned Recurrent Computation** (or keep original performing/preserving title). Abstract structure: problem, finite compositional proof language, strong dual separation, attention and Deep Thinking native timing, proof-directed scheduling, scope. Avoid headline "all arithmetic" or "first exact Transformer".

Main narrative:

1. **Common proof task** (one schematic figure): structure/spec, native trajectory, region/phase obligations and deadline. Correct / refuted / class-impossible / unknown are distinct. Expose lifting proof.
2. **Central paired result**: explicit C(Q) strict class separation, fine certificate, and separate stream2 exact semantically invisible edit with opposite native permanent correctness. These are stronger than generic global contraction observations. Include compact statement and mandatory-hull proof in main text, serialized margins in supplement.
3. **How progress is expressed in more expressive recurrent dynamics:** NAND depth induction and census (positive reference); adder history and waves; attention P2-11/12 plus P2-13 negative checkpoint. Present all attention checkpoints/languages separately. Show a figure comparing certified native trajectories and permanent wrong prefixes, not just final scores.
4. **Entry vs persistence and complexity:** Deep Thinking certified native directional lower bound, weighted and unweighted same nominal operator, conditional tiled region. Do not imply full arbitrary-length native theorem; report exact language and clean error model.
5. **Proofs change execution:** certified NAND scheduling and work counts, wall time caveat and conventional implementation baseline. Latent reuse as carefully scoped empirical implication, not a formal theorem.
6. **Scope, comparisons, failures:** table of certified language, disturbance timing, native/conditional, deadline, proof class, model identity, finite empirical denominators, replay. Quantify coverage of restricted languages and expose certification census denominator and unknowns. Noise training history and small width-two fallback move to supplement.

Publication-ready evidence already exists for items 2–5, apart from writing and verifying the common abstraction statement. The major scientific upgrade would be to demonstrate automatic discovery across a held-out architecture/domain, or prove a novel quantitative compositional completeness/separation result. Neither is needed to start revising the manuscript. Do not freeze or narrow the broader agenda merely to optimize the next manuscript.

## 6. Cross-check before incorporating

- Source proofs consulted: [adder class separation](../../experiments/paper2_abstraction_separation_20261205/RESULTS.md), [native counterexample and repair](../../experiments/paper2_adder_geometry_20261205/RESULTS.md), [mixed trace lifting](../../experiments/paper2_relational_trace_20261203/RESULTS.md), [Deep Thinking weighted halfline](../../experiments/paper2_dt_front_20261205/RESULTS.md), [attention native/negative theorem](../../experiments/paper2_progressive_transformer_20261205/RESULTS.md). Findings evidence and statuses remain unchanged.
- No experiment launched; no manuscript edits; no new formal checker result; no new literature audit. Prior art already acknowledged in [PRIOR_ART_MAP.md](PRIOR_ART_MAP.md); targeted primary-source comparison is needed before claiming originality of common frameworks, template support arguments, relative finite abstraction and context equivalence.
