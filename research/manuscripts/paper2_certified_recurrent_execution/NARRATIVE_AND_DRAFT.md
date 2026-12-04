# Paper 2 — Narrative Blueprint & Consequence-First Draft

**Working Title:** *From Empirical Extrapolation to Formal Guarantees: Invariant-Region Certification of Learned Recurrent Computation*

**Target Venues:** NeurIPS / ICML / ICLR (Mechanistic Understanding, Length Generalization, or Formal Verification of Neural Networks) — currently ready as a crisp **Workshop / Short Paper / arXiv Note**, and upgradable to a **Main-Track Spotlight** via Wishlist Items W1–W3 in [WISHLIST.md](WISHLIST.md).

**Editorial Tagging:**
- `[VERIFIED]` = Supported right now by locked, exhaustively verified artifacts in [SELECTED_EVIDENCE.md](SELECTED_EVIDENCE.md).
- `[WISHLIST -> W#]` = Broader, higher-impact claim we *want* in the final paper, explicitly linked to the missing demonstrated action in [WISHLIST.md](WISHLIST.md).

---

## 1. The Single Spine (One-Sentence Takeaway)

> **Hidden-state noise during terminal-only training turns a learned recurrent network into a self-correcting dynamical system whose exact arbitrary-depth execution can be formally certified via rational interval arithmetic—moving length generalization from empirical hope to finite-time mathematical proof, while our 109-operation census pinpoints the exact boundaries where the mechanism breaks.**

---

## 2. Draft Abstract (Consequence-First)

Recurrent neural networks trained on small algorithmic instances routinely fail when unrolled to larger inputs ("overthinking" and state drift), and even when they appear to extrapolate empirically, finite test sets offer no guarantee that they will not fail at the next depth. We show that injecting **calibrated hidden-state noise during terminal-only training** induces **bounded, self-correcting invariant regions** in a learned network's recurrent dynamics—enabling a **machine-checked, exact rational-interval proof** of arbitrary-depth correctness on an *actual, unmodified trained neural network* `[VERIFIED]`. Specifically, for an archived **22-parameter** recurrent network trained via terminal-only RL solely on Boolean trees with at most 8 leaves, we prove that for *every* finite acyclic NAND circuit of arbitrary size, fanout, and depth $D$, every gate enters a certified correct-readout invariant region by tick **$15 + 5D$** and remains permanently correct thereafter—even under worst-case bounded perturbation ($10^{-5}$ per step, covering IEEE float32 rounding under stated libm bounds) `[VERIFIED]`. Empirically, the frozen 22-parameter model executes 64-bit multiplication (73,511 gates), 1024-bit addition, 64-element sorting, and 100,000-gate DAGs with zero error, while a noise-trained 5-bit recurrent adder extrapolates to **256-bit exact addition (192/192, 99.04% expected)** where ordinary training collapses to ~0% `[VERIFIED]`. Crucially, a systematic **109-operation census** and multi-domain negative controls establish what noise regularization is *and is not*: it is **not** exclusive to reinforcement learning (noisy cross-entropy reproduces the gain), **not** a universal solver for arbitrary high-cardinality tables or multi-object planning (Lights Out, sliding-tile, Sokoban), and **not** proof of global contraction—it is a dynamical-stability bias that creates certifiable local attractors when the task admits compact compositional state `[VERIFIED]`. *[Target closing sentence once W1–W2 land: We generalize this invariant-region certification pipeline across multiple seeds, higher-dimensional algorithmic benchmarks, and recurrent-depth Transformers `[WISHLIST -> W1, W2, W3]`.]*

---

## 3. Draft Introduction (4-Paragraph Peyton Jones Formula)

### Paragraph 1 — The Concrete Bottleneck
A central goal of neural algorithmic reasoning—exemplified by *Deep Thinking* recurrent networks and looped Transformers—is to train a parameter-shared model on small problem instances and unroll it at test time to solve arbitrarily larger ones. Yet standard training produces brittle, horizon-specific transient dynamics: unrolling beyond the training depth causes state drift and catastrophic collapse ("overthinking"), and even when empirical extrapolation succeeds on a benchmark, we have no mathematical certificate that the learned network actually implements a durable algorithm.

### Paragraph 2 — Why the Status Quo Fails
Existing approaches either (a) rely on specialized architectural crutches or progressive-loss schedules that still offer only *empirical* extrapolation checks on finite test horizons, or (b) construct hand-crafted / quantized weight matrices (e.g., RASP compilations) to prove expressivity rather than certifying *actually learned* weights. Neither answers the core mechanistic question: **what dynamical property separates a learned network that collapses at depth from one that executes stably forever—and can we formally verify it on real trained weights?**

### Paragraph 3 — The Core Insight (Consequence First)
We show that training with **hidden-state perturbations** (noise regularization) reshapes the recurrent map so that valid computational states become **bounded, finite-time invariant regions**—meaning states perturbed by upstream transient noise or numerical rounding are pulled back into regions with strictly positive readout margin. Once those regions exist, arbitrary-depth length generalization stops being an empirical guess and becomes a **one-time, depth-independent inductive proof**: verify a finite set of interval-box transitions in exact rational arithmetic, and correctness for *all* finite depths $D$ follows by induction in $O(D)$ ticks.

### Paragraph 4 — Explicit Contributions (1-to-1 Mapped to Sections)
- **First exact rational-interval execution certificate for an actually trained recurrent network (Section 3):** On an unmodified 22-parameter terminal-RL network trained only on ≤8-leaf NAND trees, we certify 5 invariant boxes in exact rational arithmetic, proving exact greedy execution on *any* finite acyclic NAND DAG in at most **$15 + 5D$ ticks** under $10^{-5}$ per-step error, with minimum real logit margin **0.1782** `[VERIFIED]`.
- **Extreme empirical extrapolation & parameter efficiency (Section 4):** Frozen noise-trained networks execute supplied 73,511-gate 64-bit multipliers, 163,841-gate graph-closure circuits, and 100,000-gate DAGs (where ordinary training scores 0%), exhibit emergent short-circuiting (depth-120 gates settling at tick 3), and extrapolate 5-bit-trained full-word addition to **256-bit exact sums (192/192)** `[VERIFIED]`.
- **Systematic boundary conditions — 109-operation census & negative controls (Section 5):** Across 109 distinct finite binary operations (1,585 training runs), supervised negative controls, and multi-action puzzles (sliding-tile, Lights Out, Sokoban), we prove that hidden-state noise is **not** RL-specific, **not** a universal length-generalizer on arbitrary nonlinear tables, and **not** a substitute for multi-object planning—sharply bounding the dynamical-stability hypothesis `[VERIFIED]`.
- *[Wishlist contribution: Automated multi-seed & higher-dimensional certification (e.g., 256-bit adder / CLRS / Deep Thinking benchmarks) + head-to-head comparison with Deep Thinking Recall/Progressive-Loss and explicit Jacobian regularizers `[WISHLIST -> W1, W2, W4]`.]*

---

## 4. Paper Structure & Figure/Table Architecture (Clean, Zero Bloat)

| Section | Core Job | Visual Anchor (Main Paper Only) |
| :--- | :--- | :--- |
| **1. Introduction** | 4-paragraph spine + contributions | **Figure 1 (Hero Phase Portrait):** The actual 2D hidden-state phase plane of the trained 22-param network showing the 5 certified invariant boxes (`L0`, `L1`, `G00`, `G01`, `G11`), the global box $[-1.00002, 1.00002]^2$, contraction arrows, and the linear readout decision boundary (margin 0.1782). |
| **2. Setup & Mechanism** | Recurrent execution interface, hidden-state noise regularization, and why finite-time invariant boxes imply depth-independent induction. | Compact formal box-induction theorem statement. |
| **3. The $15 + 5D$ Formal Certificate** | Exact dyadic rational arithmetic verification of the 25 ordered predecessor-region transitions, entry-tick bounds (3/4/5 ticks), and IEEE float32 rounding corollary ($2.299 \times 10^{-6} + 7.701 \times 10^{-6} \le 10^{-5}$). | **Table 1:** The 5 certified rectangles (exact coordinates, entry ticks, min logit margin) + exact machine-arithmetic error budget. |
| **4. Empirical Extrapolation & Emergent Behavior** | Large frozen NAND circuits (up to 163k gates), 22-param vs. 2,242-param efficiency, emergent short-circuiting, and 5-bit→256-bit full-word addition (where the circuit is *not* supplied). | **Table 2:** Curated 6-row large-circuit execution table (64b mul, 1024b add, 64-elem sort, 100k DAG, 163k closure) + **Figure 2:** 5-bit → 64/128/256-bit whole-word addition extrapolation curve (Fixed vs. Noise 0.1 vs. Noise 0.3 vs. Logit noise). |
| **5. Boundaries & Negative Controls** | 109-operation census (RL vs. CE across cardinalities 2–32), direct-large-task compute control, and negative puzzle controls (sliding tile, Lights Out, Sokoban, 8-way arity). | **Figure 3:** Cardinality 2→32 OOD accuracy curve (RL vs. CE, Ordinary vs. Noise) showing exactly where noise helps and where arbitrary tables fail. **Table 3:** Compact boundary summary (what works vs. what fails). |
| **6. Related Work & Limitations** | Position cleanly against *Deep Thinking* (Schwarzschild/Bansal), RASP / RASP-L, Neural Cellular Automata (NCA), formal NN verification ($\alpha,\beta$-CROWN / interval bound propagation), and explicitly state scope limits (2D certificate, supplied DAGs, non-uniqueness of noise). | — |

---

## 5. Audit: Where Current Claims Are Still Too Specific (Feeds `WISHLIST.md`)

1. **Abstract & Theorem 1:** Our formal $15+5D$ certificate currently covers **one single 22-parameter, 2-channel network (seed42)** executing **supplied acyclic NAND graphs**. A skeptical NeurIPS/ICLR reviewer will say: *"2D interval boxes on a 22-parameter toy NAND net are cute—does this certification paradigm scale beyond 2D, beyond one seed, or to tasks where the computation graph isn't handed to the network?"* → **Triggers Wishlist W1 & W2.**
2. **Related Work / Baselines:** We have not run a direct, matched-architecture head-to-head comparison against **Deep Thinking (Recall + Progressive Loss)** or standard **explicit spectral/Jacobian/consistency regularizers** on a standard public benchmark (e.g., *Deep Thinking* prefix-sum/maze or CLRS). → **Triggers Wishlist W4.**
3. **Frontier Bridge:** The paper stops at tiny NumPy recurrent nets; connecting even *one* diagnostic to a **Looped Transformer** (showing whether inter-loop noise induces measurable invariant-basin stability) turns it from a theoretical curiosity into a frontier architecture paper. → **Triggers Wishlist W3.**
4. **Mechanism Honesty:** We must keep the strict boundary that *invariant regions $\neq$ global Jacobian contraction* and that *logit noise* also achieved 87.57% at 32-bit addition (29.69% at 256-bit). Never oversell hidden noise as the unique mechanism.
