# Paper 1 — Narrative Blueprint & Consequence-First Draft

**Working Title:** *Optimize Before You Select: Portfolio Inversion and Certified Pre-Generation Pruning in Neural–Classical Synthesis*

**Target Venues:** NeurIPS / ICML (ML for Systems / Hybrid Search), DAC / ICCAD, or *Quantum* (depending on whether Wishlist Items W1–W2 are executed; see [WISHLIST.md](WISHLIST.md)).

**Editorial Tagging:**
- `[VERIFIED]` = Supported right now by locked, exhaustively verified artifacts in [SELECTED_EVIDENCE.md](SELECTED_EVIDENCE.md).
- `[WISHLIST -> W#]` = Broader, higher-impact claim we *want* in the final paper, explicitly linked to the missing demonstrated action in [WISHLIST.md](WISHLIST.md).

---

## 1. The Single Spine (One-Sentence Takeaway)

> **When a fast, deterministic local optimizer sits downstream of a neural generator, selecting the best raw neural draft before optimizing is backwards: compiling a small portfolio before selecting cuts neural calls by 6.2× at matched quality, while exact mathematical lower bounds safely prune uncompetitive branches *before* the neural solver is ever called—and we characterize the exact variance and hardware conditions under which this inversion fails.**

---

## 2. Draft Abstract (Consequence-First)

Neural–classical synthesis pipelines—spanning quantum circuit synthesis, combinatorial routing, and code optimization—overwhelmingly follow a **Generate–Select–Optimize** workflow: sample a large pool of expensive neural drafts, pick the highest-scoring raw candidate, and run a classical optimizer on the winner. We show that this ordering wastes the majority of inference compute because raw draft cost is a systematically misleading proxy for post-optimization basin quality. On locked 8-wire CNOT circuit synthesis with a frozen AlphaCNOT policy, **35% of targets exhibit rank reversal** where even compiling every tied raw-shortest draft misses the best compiled candidate `[VERIFIED]`. Simply inverting the pipeline to **Generate–Optimize–Select**—compiling all 8 drafts instead of generating 50 and compiling the raw winner—achieves comparable gate count (**18.26 vs. 18.31 gates**) at **6.2× fewer neural model calls** (17,982 vs. 111,379) and **4.7× lower warm wall-clock time** `[VERIFIED]`. When early pruning *is* required across large search spaces, we show it should be governed by **exact mathematical lower bounds** rather than heuristic raw scores: we introduce a complementary *missing-control* CNOT lower bound that certifies 2,160 additional 4-wire optima beyond the published Bu–Fan–Joo bound (15,844/20,160 combined), accelerates exact 6-wire repair by **4×**, and eliminates **67% of neural queries** on 64-wire layout screening with zero loss of compiled finalists `[VERIFIED]`, alongside a 4-wire projected routing bound that cuts exact 10-qubit A\* expansions by **880×** `[VERIFIED]`. Finally, cross-domain controls on SAT, clustered TSP, compiled-reward RL, and native ARM/AMD/GFNI execution establish **when delaying selection fails**: stochastic downstream finishers create continuation-luck illusions (9/13 SAT reversals vanish on fresh seeds), early greedy racing loses at equal work, and abstract gate count can invert physical hardware latency `[VERIFIED]`. *[Target closing sentence once W1–W2 land: We unify these findings into a quantitative decision rule for hybrid neural–classical inference across circuit, routing, and program synthesis `[WISHLIST -> W1, W2]`.]*

---

## 3. Draft Introduction (4-Paragraph Peyton Jones Formula)

### Paragraph 1 — The Concrete Bottleneck
Hybrid neural–classical solvers pair an expensive learned generator (which explores global structure) with a fast classical optimizer or local rewriter (which cleans up local redundancy). In practice, inference budgets are dominated by neural forward passes—often tens of thousands of model calls per instance—yet practitioners routinely run the classical optimizer only *once*, at the very end, on whichever raw draft looks shortest or highest-scoring.

### Paragraph 2 — Why the Status Quo Fails
This **Generate–Select–Optimize** convention rests on an untested monotonicity assumption: that the best raw draft lies in the best post-optimization basin. We show this assumption fails routinely and severely. A draft that is 2–6 gates longer in raw form frequently exposes local commutation and cancellation structure that collapses dramatically under a cheap deterministic rewriter, overtaking every raw-shortest competitor. Conversely, when practitioners try to save neural calls by pruning branches heuristically *before* generation, they discard winning basins without knowing it.

### Paragraph 3 — The Core Principle (Consequence First)
We advocate a simple structural inversion—**Optimize Before You Select, and Prune Only What You Can Certify**—governed by two complementary mechanisms:
1. **Delay irreversible selection until after cheap deterministic optimization.** Replacing 50 raw-selected drafts with 8 compile-then-select drafts shifts compute from expensive neural proposals to cheap local resynthesis, collapsing model calls by an order of magnitude while preserving (or improving) final quality.
2. **Replace heuristic early pruning with exact, cheap mathematical lower bounds.** Whenever a branch's provable minimum cost already exceeds the current top-$K$ threshold, it can be pruned *before* invoking the neural solver—guaranteeing identical finalists while avoiding wasted neural inference.

### Paragraph 4 — Explicit Contributions (1-to-1 Mapped to Sections)
- **Empirical law of post-optimization rank reversal & 6.2× call reduction (Section 3):** On locked 8-wire and 9–15-wire CNOT synthesis benchmarks, we demonstrate frequent rank reversal (35/100 locked targets) and show that compile-before-select matches a 50-draft baseline using 8 drafts (**6.2× fewer neural calls**, **18.26 vs. 18.31 gates**), with exact truth-table verification on every output `[VERIFIED]`.
- **Certified pre-generation pruning & exact lower bounds (Section 4):** We prove a complementary *missing-control* CNOT lower bound (certifying 15,844/20,160 4-wire optima when combined with Bu–Fan–Joo, cutting 6-wire exact repair by **4×**, and cutting 64-wire neural queries by **3×** with identical compiled finalists) and a 4-wire projected routing bound (cutting 10-wire A\* expansions from 713,309 to 810) `[VERIFIED]`.
- **Exact boundary conditions & negative controls (Section 5):** Through controlled replays on SAT (64 fresh continuation seeds), clustered TSP (POMO + 2-opt equal-work racing), compiled-reward RL training, and native ARM/AMD/GFNI hardware execution, we delineate *exactly when* delayed selection fails—exposing stochastic continuation luck, abstract-vs-hardware objective inversion, and the failure of naive compiled-reward RL `[VERIFIED]`.
- *[Wishlist contribution: Generalization to a second non-circuit deterministic-finisher domain + quantitative cost-variance decision criterion `[WISHLIST -> W1, W2]`.]*

---

## 4. Paper Structure & Figure/Table Architecture (Clean, Zero Bloat)

| Section | Core Job | Visual Anchor (Main Paper Only) |
| :--- | :--- | :--- |
| **1. Introduction** | 4-paragraph spine + contributions | **Figure 1 (Hero Schematic):** *Generate–Select–Optimize* (50 drafts → pick raw best → compile → 18.31 gates, 111k calls) vs. *Certified-Prune + Generate–Optimize–Select* (8 drafts → compile all → select → 18.26 gates, 18k calls), with real matrix #56 witness (`20→20` overtaken by `26→19`). |
| **2. Framework** | Formalize the 3-stage pipeline (Proposer, Finisher, Admissible Bound); define Rank Reversal Rate $\rho$ and Finisher Variance $\sigma$. | Compact notation box (½ column). |
| **3. Compile-Before-Select** | Locked 100 GL(8) panel + 108 public 9/12/15-wire screened layouts; exact verification & warm/cold timings. | **Table 1:** The 4-arm locked GL(8) comparison (gates, model calls, warm/cold seconds) + 9/12/15-wire scale row. **Figure 2:** Raw rank vs. compiled rank scatter showing the 35/100 rank reversals. |
| **4. Certified Pre-Generation Pruning** | Missing-control bound theorem + complementarity to Bu–Fan–Joo (2024); 6-wire exact repair; 64-wire finalist-preserving pruning; 4-wire projected routing bound. | **Table 2:** Exact 4-wire population census (20,160 maps: Changed-Wires vs. Missing-Control vs. BFJ vs. Max) + 6-wire repair & 64-wire pruning speedups + 10-wire routing A\* reduction. |
| **5. When Delayed Selection Fails** | Four sharp boundary controls: (a) SAT continuation-seed variance, (b) TSP equal-work racing & LKH baseline, (c) why compiled-reward RL failed, (d) CNOT count vs. ARM/AMD/GFNI hardware reality. | **Figure 3 (2×2 Failure Boundary Grid):** (a) SAT 64-seed replay reversal, (b) TSP overtake trajectory vs. equal-work racing loss, (c) CNOT rewrite → ARM/AMD byte inversion, (d) GFNI vs. XOR hardware speedup. |
| **6. Related Work & Discussion** | Position cleanly against AlphaCNOT, Patel–Markov–Hayes (PMH), Bu–Fan–Joo (2024), Best-of-$N$ reranking, and classical EDA/SAT/LKH. State explicit limitations. | — |

---

## 5. Audit: Where Current Claims Are Still Too Specific (Feeds `WISHLIST.md`)

1. **Abstract sentence 3–4:** Currently only proves the **6.2× speedup** on CNOT synthesis (using one frozen model, AlphaCNOT). On TSP we showed rank reversal (22/64 clustered), *not* a net win over LKH. → **Triggers Wishlist W1.**
2. **Section 2 / Section 5:** We have strong *empirical* failure modes (SAT variance, TSP racing, GFNI), but no compact **analytical condition** predicting *a priori* when Compile-Before-Select beats Generate-Select-Optimize. → **Triggers Wishlist W2.**
3. **Section 5(c):** We report that training directly on compiled gate count failed, without yet isolating *why* (diversity collapse vs. credit assignment) or testing a **Best-of-$K$ / Portfolio RL** fix. → **Triggers Wishlist W3.**
4. **Section 4:** The missing-control bound is proved for all-to-all unit-cost CNOTs without ancillas; the 4-wire routing bound loosens at 28 qubits (bound 65 vs. 332 route). → **Triggers Wishlist W4 (scope clarity + classical competitor parity).**
