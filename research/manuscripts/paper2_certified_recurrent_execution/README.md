# Paper 2 — reliable learned computation

**Research landing page (2026-12-05).** The program concerns reliable learned computation across increasingly expressive architectures, not merely noise-induced length extrapolation.

## Start here

| Document | Purpose |
|---|---|
| [Master findings and evidence ledger](FINDINGS.md) | Canonical current research map: ranked findings, exact theorem scopes, empirical witnesses, negative controls and source links (P2-01–19). |
| [Research agenda and ambitions](RESEARCH_AGENDA.md) | Reviewer objections, open proof obligations, all A–P programs and long-horizon research consequences. |
| [Council synthesis](COUNCIL_SYNTHESIS.md) | Cross-disciplinary synthesis, proposed theory, ambitious experiments and manuscript revision plan. |
| [Prior-art map](PRIOR_ART_MAP.md) | Established work, distinguishing contributions, strong controls and limits of novelty claims. |
| [Detailed selected evidence](SELECTED_EVIDENCE.md) | Chronological evidence packet with exact numbers and later handoffs; retained as source detail. |
| [Independent source and mathematical audit](SOURCE_AUDIT.md) | Precise proof semantics and verified literature metadata. |
| [Artifact index](ARTIFACT_INDEX.md) | Frozen weights, certificates, checker and figure provenance, replay commands and artifact limitations. |

## Manuscript and provenance

- [Frozen manuscript PDF](manuscript.pdf) and [LaTeX source](manuscript.tex); [scientific scope lock](SCOPE_LOCK.md).
- [Targeted sprint](SPRINT_20261205.md), [open discovery portfolio](AMBITION_PORTFOLIO.md), [review regrounding](RESEARCH_REGROUNDING.md), [historical next frontier](NEXT_FRONTIER.md), [wishlist](WISHLIST.md), [original narrative](NARRATIVE_AND_DRAFT.md).
- [Paper 1 handoff](HANDOFF_FROM_PAPER1_20261205.md), [F12/F13 portfolio handoff](../../handoffs/portfolio_20261205/PAPER_2.md), [thread charter](../../frontier/thread_amendments_20261204/paper2.md).

The PDF is a frozen draft, not a complete current evidence inventory. Build in this directory with `latexmk -pdf -interaction=nonstopmode -halt-on-error manuscript.tex`. Existing vector figures and original experiment paths remain untouched. New results and handoffs in the master ledger do not automatically revise the manuscript or certify previously unknown claims. Human authorship, venue formatting, final review and external submission remain separate.
