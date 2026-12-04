# Strict ML Paper-Writing Guide (Shared Editorial Contract)

Synthesized from **Simon Peyton Jones** (*How to Write a Great Research Paper*), **Zachary Lipton & Jacob Steinhardt** (*Heuristics for Scientific Writing*, *Troubling Trends in Machine Learning Scholarship*, *Advice for Authors*), **Bill Freeman** (*How to Write a Good CVPR/NeurIPS Submission*), and exemplar papers (*AlphaDev*, *AlphaTensor*, *Bu–Fan–Joo 2024*, *Deep Thinking* NeurIPS 2021/2022).

## Non-Negotiable Rules for Both Manuscripts

1. **Consequence first, results second.**
   - A paper is a vehicle for communicating **one sharp, memorable, widely applicable principle**—never a chronological lab notebook or a "mumbo jumbo of results."
   - Every section, table, and figure must serve the single central spine. If an experiment does not directly test or bound a claim in the Introduction, cut it or demote it to the Appendix.

2. **The 4-Paragraph Introduction Formula (Peyton Jones):**
   - **Paragraph 1 — The Problem:** Start immediately inside the concrete bottleneck (zero generic *"Deep learning has revolutionized..."* fluff).
   - **Paragraph 2 — The Status Quo & Why It Fails:** Explain what practitioners/prior work do and the exact structural reason it breaks.
   - **Paragraph 3 — The Core Insight / Consequence:** State the single intuitive idea and *why* it works.
   - **Paragraph 4 — Explicit Contributions:** 3–4 crisp, falsifiable bullets mapping **1-to-1** to the evaluation sections and figures.

3. **Abstract Gives Away the Ending Immediately (Lipton):**
   - Never write a mystery novel. In 5–6 sentences: (1) Bottleneck, (2) Core insight, (3) Method/theorem, (4) Strongest 2–3 quantitative headlines, (5) Exact boundary condition / practical consequence.

4. **Strict Claim-to-Evidence Hygiene (Steinhardt & Lipton):**
   - Operationalize every term; never overload loaded words (*"contraction"*, *"superposition"*, *"optimal"*, *"generalizes"*).
   - Separate **Verified Now** claims from **Target General Claims** (which go straight into `WISHLIST.md` as concrete demonstrated actions, never smuggled into prose).
   - Negative controls are **not** embarrassments—they are what turn an empirical trick into a scientific law. Put the exact failure boundary in the main paper.

5. **Visual & Quantitative Restraint (Freeman):**
   - Aim for **3–4 self-explanatory figures** and **2–3 compact main tables**. A tired reviewer skimming only the Abstract, Introduction, and Figure captions should grasp the entire paper in 5 minutes.
   - Every number in `SELECTED_EVIDENCE.md` must link directly to its immutable verified source artifact in this repository.
