# AlphaBound — independent research program
2026-12-04 | User-directed separation from [Quantum Circuit Mathematics](QUANTUM_CIRCUIT_MATHEMATICS_CHARTER.md). Supersedes the mandatory quantum-routing first-contact constraint in the historical Track II-A charter and [amendment](ALPHABOUND_AMENDMENT_20261204.md).

## Mission

Discover a genuinely better learning-based method for discovering useful mathematical knowledge, rather than merely generating candidate answers or improving approximate search. The method should identify principles that change what can be solved and transfer beyond one circuit family or one target.

Objects of discovery:
1. Admissible bounds.
2. Necessary structural properties and infeasibility/obstruction certificates.
3. Symmetry and equivalence theorems.
4. Sound decomposition principles.

Start with objects whose proof obligations and downstream utility can be made precise, without restricting the long-term object or domain.

## Independent success criteria

The scientific claim concerns the **discovery method**, not just the artifact. Compare learning-based proposal/selection with strong classical enumeration, CEGIS, symbolic search and AlphaEvolve/FunSearch-style evolutionary proposal at comparable total discovery cost. Test held-out problem families, transfer and novel instances; charge proposal generation, training, refutations, formal proof checking and integration. A candidate that passes small-n tests is not a universal theorem: independently certify the exact statement before using it for unconditional pruning. Measure downstream usefulness separately (e.g. search nodes, elapsed time, proof strength or an exact result).

A novel manually discovered theorem is useful shared evidence, but not proof that AlphaBound works. A learned system that discovers useful known or new mathematics markedly more efficiently than strong rivals can establish a discovery-method advance even without setting a quantum record. The highest ambition is a method that discovers previously unknown consequential mathematics across domains.

## Independent priorities

| Opportunity | Why useful | Decision |
|---|---|---|
| Residual-to-certificate discovery | Exact residual examples expose failures of existing mathematical knowledge | Primary candidate: learn which counterexamples suggest complementary symbolic rules; compare enumeration/CEGIS on a fixed certificate language |
| Circuit synthesis/routing | F29 and F32 provide exact certificates and residuals | Available testbeds, not prerequisites or required first domain |
| Coding theory and combinatorial obstructions | F33 has exact protected-word constraints and an unresolved larger construction | Candidate independent domain for bound/obstruction discovery |
| Other discrete mathematics and formal mathematics | Distinct proof obligations and verification infrastructure | Open; select by scientific consequence, proof tractability and meaningful classical baseline |

Do not conflate discovery of an admissible bound with optimizing a search policy. Domain choice is based on the hypothesis; 28-qubit routing is one option, not an obligatory first run. A proposed first-contact experiment must pin the target domain, certificate language, verifier, strongest baselines and decision before compute. Select one concrete wedge for implementation while retaining broad research questions. No unrelated quantum result, paper submission or Track I gate is required.

## Shared foundations, separate evidence

F29 and F32 belong to Quantum Circuit Mathematics as mathematical results. F33 belongs to mathematical obstruction evidence; any of these can supply AlphaBound data, checks or baselines. None demonstrates learned automated discovery. Existing archived failed methods and negative controls remain binding evidence without becoming domain-wide bans.

The learned coordinated barrier-crossing program (historical Track II-B) remains separate from AlphaBound: it learns coordinated solution maneuvers, not necessarily mathematical theorems. Its classical LNS and transfer requirements remain unchanged. No new experiment or compute launched in this charter.
