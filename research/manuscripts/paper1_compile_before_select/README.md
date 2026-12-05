# Paper 1A — Exact CNOT synthesis and compiler-aware construction

**Start here:** [Paper 1 research headquarters](../PAPER_1_START_HERE.md) · [Paper 1A claim/evidence ledger](EVIDENCE_LEDGER.md) · [ambitions](../PAPER_1_AMBITIONS.md) · [prior work](../PAPER_1_PRIOR_WORK.md).

**Active math-first manuscript:** [PDF (9 pages)](math_first/manuscript.pdf) · [LaTeX](math_first/manuscript.tex) · [source and scope](math_first/README.md). Learned compiler-aware construction is an independent open research track; no learned win is a prerequisite for this mathematical manuscript.

**Active development:** [Unified quantum and AlphaBound evidence](QUANTUM_INTEGRATION_1A.md) · [Paper ownership](PAPER_CONTAINER_ROUTING.md) · [Discovery round](DISCOVERY_ROUND_20261205.md). Routing theory is now [Paper 1B](../paper1b_jit_qubit_routing/README.md); learned recurrent computation is Paper 2. The following is the immutable checkpoint-v1 manuscript package, not the new paper scope.

- [Read the complete manuscript (PDF)](manuscript.pdf)
- [LaTeX source](manuscript.tex)
- [AlphaBound writer handoff for Papers 1A, 1B and the separate classical results](ALPHABOUND_HANDOFF.md)
- [Artifact and reproducibility index](ARTIFACT_INDEX.md)
- [Independent claim and source audit](SOURCE_AUDIT.md)
- [Experimental scope lock](SCOPE_LOCK.md)

Build from this directory with `latexmk -pdf -interaction=nonstopmode -halt-on-error manuscript.tex`. The three vector figures are checked in; regenerate them from the locked evidence using `python3 figures/make_figures.py` (Matplotlib). No experiments are rerun. The manuscript is a full draft, not a submission; choose venue, authorship and affiliation before external release.
