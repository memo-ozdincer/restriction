# Paper 1 research headquarters
**Evidence cutoff:** December 5, 2026. **Owner:** Paper 1A and Paper 1B, not an agent thread. This is the controlling navigation for research and writing. Original tagged checkpoint `paper1-checkpoint-v1` remains an immutable fallback; existing PDFs are source drafts, not final combined manuscripts.

## The two papers in one minute

| | Paper 1A — Exact CNOT synthesis & compiler-aware construction | Paper 1B — JIT qubit routing theory |
|---|---|---|
| Central question | Can we derive stronger mathematical evidence about circuit synthesis and use that evidence to produce better verified circuits with less downstream computation? | On which hardware graphs is globally optimal SWAP routing possible without ever anticipating a later interaction? How much anticipation is needed when it is not? |
| Strongest defensible result | All-width write-budget obligations, exact restriction-cost obstruction, compressed quotient bounds: substantial complete GL5 tightness gains and matched repair-search consequences. | All-width structural iff theorem: complement components are cliques or C5, or hardware is P4; robustness, anticipation and path locality theorems. |
| Strong engineering witness | 773 same repairs, 4.55M→265,875 nodes; seven-wire PDB 72.8× warm node reduction; exact constrained scheduler 1.99× live and packed prep 1.9×. Cost regimes differ. | O(m) exact star cost evaluation; complete ten-vertex pentagon-join orbit audit; optional ordered-routing projected A* witness. |
| High-ceiling ambition | Learn constructions that an actual downstream solver optimizes exceptionally well, discover proof-bearing bounds and remove unnecessary computational work without changing final objective. | Understand the limits and necessity of anticipatory computation, find tight locality/parallel laws and connect structural theorems to real algorithms. |
| Current limitation | Neither projection tightness nor reduced neural calls proves an end-to-end win over strongest classical solvers. Cold table cost, incumbent ranking, and the fixed-chunk interface matter. | Exact theorem is an existence statement for unit SWAPs and zero-cost interactions. No general constant path ratio, full parallel class or real-device speed claim. |
| Writing status | Checkpoint PDF plus mathematical source supplement. Need deliberate new combined draft; exact hypothesis framing depends on unresolved construction outcomes. | Strong self-contained scope locked; editable base proof draft plus later quantum theorems. Can assemble complete manuscript now without new research. |

## Where to go
- **Paper 1A:** [container](paper1_compile_before_select/README.md) · [claim and evidence ledger](paper1_compile_before_select/EVIDENCE_LEDGER.md) · [unified quantitative evidence and proofs](paper1_compile_before_select/QUANTUM_INTEGRATION_1A.md) · [mathematical source draft](math/paper1a_cnot/manuscript.md).
- **Paper 1B:** [container](paper1b_jit_qubit_routing/README.md) · [claim and evidence ledger](paper1b_jit_qubit_routing/EVIDENCE_LEDGER.md) · [theorem scope lock](paper1b_jit_qubit_routing/SCOPE_LOCK.md) · [mathematical source draft](math/paper1b_routing/manuscript.md).
- **Both:** [Prior-work and novelty map](PAPER_1_PRIOR_WORK.md) · [ambitions, research questions and status](PAPER_1_AMBITIONS.md) · [artifact inventory and validation](PAPER_1_ARTIFACTS.md) · [writing guide](PAPER_WRITING_GUIDE.md).
- **Scope/ownership:** [paper container map](paper1_compile_before_select/PAPER_CONTAINER_ROUTING.md). Neural recurrent verification is Paper 2; GF32 MC/g-XOR/AES classical results are provisional Paper 3; constant-weight codes and sorting networks remain separate research. Archive cross-references are not claims in either Paper 1.

## Editorial judgment
**Most impressive (mathematical):** 1B's exact classification, exact anticipation formula/broom and locality structure; 1A's complementary write-history proof family and 10-vs-8 restriction obstruction. These give precise all-width consequences and new questions; their worth does not depend on ML performance. 
**Most impressive (algorithmic):** 1A's 61.30% structural GL5 tightness without high-fidelity tables, 86.47% projected portfolio and exact search compression; 1B's star evaluator and full join check. Cite exact proof scopes, not acceptance predictions or first-in-literature claims.
**Most exciting open research:** a learned constructor that exploits an unchanged downstream solver, judged against strong classical construction and equal true compute; interaction-aware proof acquisition, automatically generated mathematical bounds, and exact optimization at harder sizes. The current learned precursor studies do not establish these claims.

Do not flatten proof, verification, performance, aspiration and negative evidence into one score. Each ledger item has a distinct finding ID, evidence status, primary source, limitation and manuscript role. For the latest quantitative values the ledgers and unified source tables take precedence over chat summaries. Preserve old results as provenance and don't silently combine counts from distinct portfolios.
