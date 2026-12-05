# Paper 1 — locked manuscript package

- [Read the complete manuscript (PDF)](manuscript.pdf)
- [LaTeX source](manuscript.tex)
- [AlphaBound writer handoff for Papers 1A, 1B and the separate classical results](ALPHABOUND_HANDOFF.md)
- [Artifact and reproducibility index](ARTIFACT_INDEX.md)
- [Independent claim and source audit](SOURCE_AUDIT.md)
- [Experimental scope lock](SCOPE_LOCK.md)

Build from this directory with `latexmk -pdf -interaction=nonstopmode -halt-on-error manuscript.tex`. The three vector figures are checked in; regenerate them from the locked evidence using `python3 figures/make_figures.py` (Matplotlib). No experiments are rerun. The manuscript is a full draft, not a submission; choose venue, authorship and affiliation before external release.
