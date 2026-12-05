# Paper 2 — research agenda and ambitions

This document distinguishes the **current manuscript**, the **active scientific frontier**, and the **longer-horizon research program**. No new results or run authorizations are implied. [Master findings](FINDINGS.md) are the evidence baseline; [original A–P portfolio](AMBITION_PORTFOLIO.md) remains intact.

The [December 5 synthesis council](COUNCIL_SYNTHESIS.md) develops this agenda into concrete designs and candidate mathematical results.

## The ambition

Learn computational systems from experience, discover their internal implementation, and establish exactly where and why they work, fail, compose, recover, and scale. Ultimately: a trained network can be turned into a proof-carrying algorithm or a verified executable, with a known input domain, computational resource bound, and physical error tolerance. This is more ambitious than verifying stable RNNs, and more precise than generic length extrapolation.

Three scientific questions are currently unusually well motivated by our own data:

1. **What is the actual computational state?** The correct carry or decoded token is not necessarily sufficient to determine a reusable representation. Discover modes, histories, spatial context, phase and relational geometry rather than assume latent semantics.
2. **How does a learned computation occur and persist?** Prove native initialization and progress separately from settled-region invariance, preserve counterexamples, derive deadlines and ideally expose hidden procedural structure.
3. **Can proofs change what is learnable or executable?** Use proof failures to distinguish bad implementations from insufficient abstractions, guide training or inference scheduling, recover after input revision, and compile to safe machine arithmetic. Compare with strong conventional methods, not just weak neural baselines.

## Current manuscript: exact next advances

| Reviewer issue | Existing response | Remaining meaningful advance |
|---|---|---|
| Case studies without common methodology | P2-07 strict class separation; P2-04/08/10 native behavior vs geometry | General finite certificate interface and soundness theorem separating coverage, initialization, transition, progress, readout and persistence; demonstrate automated synthesis reuse across architectures. |
| Exponential language coverage loss | P2-06 K2 certificate; P2-08 actual universal counterexample for stream2 | Diagnose stream1 with unrestricted mixed words; if competent, discover relational/spacetime proof; if refuted, document exact witness before new training. Do not waste proof search on false stream2 theorem. |
| Deep Thinking conditional only | P2-09 native length161; P2-10 exact lower bound | Find boundary launch, front migration and collision proof on existing H64 model; test whether proposed templates correctly describe native trajectories. General inputs would be a further breakthrough. |
| Tiny Transformer fallback | P2-11/12 two independent upgrades; P2-13 permanent failure | Retain real unbounded restricted-language theorems in main narrative; improve mixed coverage/architecture scale, not more length2 cases. |
| Weak reproducibility | Existing exact replay, checksums, artifact index | One-command independent proof runner, explicit certificate format and all numerics/provenance; include compact NAND proof itself and report missing bulk artifacts honestly. |
| No verifier comparisons | P2-07 scoped impossibility, K2 vs K3; P2-10 weighted norm succeeds | Matched ordinary boxes, history, relational, alternative norms and return periods; report verified coverage, tolerance, margins, synthesis/check time, manual inputs and UNKNOWN. |
| Practical significance | P2-14 real certified update reduction, mixed wall costs | Machine-specific rounding certificate, actual timing, compare conventional exact implementation. |
| Very small robustness radii | Exact-real guarantees reported separately | Search maximum certifiable radius with fixed geometry vs refined geometry; distinguish proof conservatism from genuine reachable failures. |

## Ambition portfolio: retain all options

| Program | Current footing | Frontier outcome worth pursuing |
|---|---|---|
| A — automatic structure discovery | P2-02 automated NAND, P2-06 hand-selected grammar/history | Infer reusable modes, grammar partitions, progress and phase from weights, specification and trajectories on unseen tasks. Generality is measured by held-out architecture/task, not collecting more handcrafted examples. |
| B — proof geometry | P2-07 exact box limitation; P2-10 weighted norm | Automatically select relational geometry, certified transformed coordinates or unions; compare to conventional weighted/ellipsoidal/zonotope approaches, with identical domains and budgets. |
| C — unrestricted arithmetic | P2-08 stream2 refuted, stream1 unknown | All operands, both carries, final carry, arbitrary width, explicit deadline and robustness on a genuinely correct frozen learned checkpoint. |
| D — abstraction complexity and completeness | P2-07 strict separation of specified classes | General soundness, robustness-to-finite-certifiability under precise hypotheses, complexity bounds and genuine separation families; spatial unboundedness needs its own assumptions. |
| E — native computation fronts | P2-09/10 | Arbitrary-length native Deep Thinking upper bound, including boundary launch and collision; eventually mixed inputs. Lower bound already significant. |
| F — learned continuous attention | P2-11/12/13, not length2 only | Broader languages and architecture sizes, direct smooth softmax/LN proofs; examine local vs global attention and robust extrapolation limits. |
| G — growing workspace/interpreter | Not established | Certify learned stack, sorting, reversal or general program simulation with expandable workspace; local semantic simulation and separate global progress proof. |
| H — learned complexity laws | P2-01/05/10/12 bounds | Infer and certify time/space complexity, compare alternative learned implementations, establish upper and lower resource laws. |
| I — fault recovery | Small bounded disturbances; wrong regions | Certified re-entry following finite faults, then explicit stochastic fault models and finite-horizon risk; no indefinite perfection for arbitrary rich persistent noise. |
| J — training for verifiability | P2-02 census, P2-18 negative controls | Use reachable refutations vs abstract failures to refine training and discover new capabilities. Independently check final models, matched strong training baselines. |
| K — verified compilation | P2-01 conditional FP32 error budget | Actual machine-level refinement, certified mixed precision or lookup tables, throughput/energy vs exact and conventional implementations. |
| L — proof-directed scheduling | P2-14 | General enough to yield real end-to-end savings on meaningful workloads; safe schedule change proofs, not estimated FLOPs alone. |
| M — incremental and continual reliability | P2-15/16; optimizer thread | Prove preserved unchanged computation and correct re-entry after changed premise; weight-perturbation robustness and retention under learning. |
| N — distributed/classical decoding | Exploratory | Local learned computation implementing graph or decoder semantics at unbounded sizes, with separate global proof. |
| O — quantum decoding | Exploratory, separate research program | Genuine learned local decoder with specified physical noise and logical-error threshold; local invariance alone cannot imply topology-level success. |
| P — proof infrastructure | Reproducible task-specific artifacts | Shared format, small trusted checker, theorem soundness internalized in proof assistant, reusable benchmark with certified/refuted/unknown outcomes. |

B+C, E, D and F are current manuscript-critical lanes; L has already produced evidence. Other programs remain open and potentially higher-upside as independent papers or future experiments. Deferral is a resource-management choice, not a literature or scientific cull. The current PDF is not a reason to stop exploring.

## Theoretical framework to develop (not a proved new theorem here)

A certificate should specify a finite mode graph or local context grammar, concrete state-region map, native initialization/coverage, local transition inclusions, progress/ranking argument with bound, correct decoding and closure after completion. Soundness would follow by induction over the relevant temporal/spatial/graph structure provided **coverage is universal for the specified language**, every local assumption is justified and all disturbance quantifiers are preserved. The interesting research is automatic synthesis, completeness under meaningful assumptions, proof complexity and strict separations—not merely stating induction.

A fixed-dimensional robust reachable set may admit finite covers with slack between genuine and certified disturbances; unbounded spatial configurations require additional compositional assumptions. A hierarchy of certificate classes needs formal inclusion definitions and actual witnesses against *every* candidate in the weaker class. Our 13-mode axis-box impossibility is one precise separation, not a proof of a universal chain between global contraction, multistep, semantic and history-aware methods.

## How proposals and future experiments should be judged

Discovery is broad; no precondition of universal applicability. Each run must state a concrete hypothesis and decision it could change. Prefer raw histories, failure witnesses, matched counterfactuals, formal bounds and new consequences over aggregate improvements alone. Maintain three outcomes: CERTIFIED, REFUTED (reachable witness), UNKNOWN (unclosed proof). Compare against the strongest available alternative, preserve exact scope, and use Trillium for substantive compute, uv environments, existing project accounting. Do not reopen frozen Paper 1. No new runs are scheduled by this document.

## Related project frontiers

- [Paper 2 charter](../../frontier/thread_amendments_20261204/paper2.md): reliable computation, not noise as a prerequisite.
- [F12/F13 handoff](../../handoffs/portfolio_20261205/PAPER_2.md): native and transferred latent interfaces, important bridge but independent of exact proof claims.
- [Frontier registry](../../frontier/README.md): optimizer retention, latent interfaces, tail acquisition. Wrong invariant geometry motivates optimizer questions, not evidence that Adam crosses a separatrix.
- [Review and regrounding](RESEARCH_REGROUNDING.md), [current sprint](SPRINT_20261205.md), [historical wishlist](WISHLIST.md), [next-frontier notes](NEXT_FRONTIER.md): retained as decision provenance, not separate automatically active queues.
