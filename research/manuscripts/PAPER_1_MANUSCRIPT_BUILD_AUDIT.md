# Combined math-paper drafting and build audit — 2026-12-05

## Scope decisions
- 1B first: complete the locked routing-theory draft, do not spend new compute to prove open parallel or path-ratio results.
- 1A: mathematical exact-synthesis paper, separate from the learned compiler-aware construction moonshot. Original checkpoint v1 remains a fallback, not overwritten.
- Paper 2 is owned by its separate paper container. No edit or submission here.

## Manuscripts and source mapping
- [Paper 1B PDF](paper1b_jit_qubit_routing/manuscript.pdf) and [editable source](paper1b_jit_qubit_routing/manuscript.md), 29 pages, two newly rendered vector figures based on exact graph examples and theorem formulas. Uses AlphaBound base proof and the quantum locked extensions; includes full elementary local case derivations, orbit base cases and path/cycle obstruction proofs. Fixed-placement scope explicit for positive anticipation budgets. Parallel matching cost is not full circuit depth. Finite Lean case checks not a claim that all proofs were formalized.
- [Paper 1A PDF](paper1_compile_before_select/math_first/manuscript.pdf) and [editable source](paper1_compile_before_select/math_first/manuscript.md), 9 pages, two vector figures from actual quantitative results. Includes all-width write-history argument, exact restriction/projection proof, explicit 10-gate construction and full 62 completion lists; exact census and implementation cost distinctions. No invented structural/projected union; 7-wire warm and cold costs separate; slower and censored cases included; no new learned performance claim. Source map: [A ledger](paper1_compile_before_select/EVIDENCE_LEDGER.md); [B ledger](paper1b_jit_qubit_routing/EVIDENCE_LEDGER.md).

## Build validation
Both standalone LaTeX files produced by Pandoc and compiled with XeLaTeX/latexmk, STIX Two Text. No missing-glyph or overfull hbox/vbox warnings in the final builds. All final pages rendered via pdftoppm and inspected in contact sheets. Adjusted heading hierarchy, appendix layout, figure placement, and removed missing-glyph arrows. The tracked build scripts reproduce figure and manuscript rendering; intermediate LaTeX files excluded. No new research experiments or independent theorem re-proving were performed during assembly. This is a layout/source consistency audit, not external peer review.

## Submission readiness
Both are complete author-review drafts. Final author proof read-through, bibliographic metadata/priority audit and venue-specific styling/anonymization/authorship/affiliation remain. No external submission, no claims of venue acceptance. Preserve the original manuscripts and source evidence while revising.
