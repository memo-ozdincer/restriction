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

Empirical length extrapolation does not establish sustained correct execution. We give an exact rational inductive certificate for an unmodified 22-parameter terminal-reward recurrent NAND executor: every gate of any finite supplied acyclic NAND graph reaches and retains a correct readout within 15+5D ticks, under arbitrary coordinatewise disturbances up to 10⁻⁵ [VERIFIED]. An automated proposal/checking pipeline now certifies 11 of 63 archived learned NAND policies (11 of 26 empirically qualified), spanning hidden dimensions 2, 4, 8 and 32, nine from arbitrary bounded starts and two with native-zero source initialization [VERIFIED]. The 2,242-parameter H32 terminal-label model certifies 32+8D ticks at disturbance 10⁻⁴; finite-precision execution requires explicit numerical assumptions. The result applies to supplied operators, not algorithm invention. Frozen noise-trained models also execute large supplied arithmetic/logic graphs; a separate learned adder extrapolates from five bits to 256, but its arbitrary-width certificate is unresolved. Two such controllers have formally certified wrong invariant regions despite correct predecessor state; exact time-indexed verification proves every one- through three-bit native input correct indefinitely (35 or 28 ticks, respectively) under bounded disturbance, without assuming global attraction [VERIFIED]. A stringent matched frozen recovery experiment on the published Deep Thinking architecture shows that ordinary clean progressive computation already recovers from substantial hidden-state variation; noise is neither necessary nor sufficient for robust semantics [VERIFIED]. [WISHLIST -> W1b, W2, W3] For five infinite-width homogeneous carry-propagation families we now have exact width-independent native transient certificates; one delayed carry wave works for every width despite certified wrong invariant regions in the same local grammar. Actual progressive Deep Thinking width64 architecture has exact finite native-entry and indefinite persistence proofs for four fixed width8 inputs [VERIFIED]. The next frontier is certifying arbitrary operand histories and richer native transient dynamics, and testing which learned architectures and objectives discover such dynamics—not assuming any specific noise mechanism.

---

## 3. Draft Introduction (4-Paragraph Peyton Jones Formula)

### Paragraph 1 — The Concrete Bottleneck
A central goal of neural algorithmic reasoning—exemplified by *Deep Thinking* recurrent networks and looped Transformers—is to train a parameter-shared model on small problem instances and unroll it at test time to solve arbitrarily larger ones. Yet standard training produces brittle, horizon-specific transient dynamics: unrolling beyond the training depth causes state drift and catastrophic collapse ("overthinking"), and even when empirical extrapolation succeeds on a benchmark, we have no mathematical certificate that the learned network actually implements a durable algorithm.

### Paragraph 2 — Why the Status Quo Fails
Existing approaches either (a) rely on specialized architectural crutches or progressive-loss schedules that still offer only *empirical* extrapolation checks on finite test horizons, or (b) construct hand-crafted / quantized weight matrices (e.g., RASP compilations) to prove expressivity rather than certifying *actually learned* weights. Neither answers the core mechanistic question: **what dynamical property separates a learned network that collapses at depth from one that executes stably forever—and can we formally verify it on real trained weights?**

### Paragraph 3 — The Core Insight (Consequence First)
We observe that several trained recurrent policies admit **bounded, finite-time invariant regions**, and prove the property by a separate exact checker—meaning states perturbed by upstream transient noise or numerical rounding are pulled back into regions with strictly positive readout margin. Once those regions exist, arbitrary-depth length generalization stops being an empirical guess and becomes a **one-time, depth-independent inductive proof**: verify a finite set of interval-box transitions in exact rational arithmetic, and correctness for *all* finite depths $D$ follows by induction in $O(D)$ ticks.

### Paragraph 4 — Explicit Contributions (1-to-1 Mapped to Sections)
- **Exact rational-interval execution certificate for an unmodified terminal-RL NAND network (Section 3):** On an unmodified 22-parameter terminal-RL network trained only on ≤8-leaf NAND trees, we certify 5 invariant boxes in exact rational arithmetic, proving exact greedy execution on *any* finite acyclic NAND DAG in at most **$15 + 5D$ ticks** under $10^{-5}$ per-step error, with minimum real logit margin **0.1782** `[VERIFIED]`.
- **Extreme empirical extrapolation & parameter efficiency (Section 4):** Frozen noise-trained networks execute supplied 73,511-gate 64-bit multipliers, 163,841-gate graph-closure circuits, and 100,000-gate DAGs (where ordinary training scores 0%), exhibit emergent short-circuiting (depth-120 gates settling at tick 3), and extrapolate 5-bit-trained full-word addition to **256-bit exact sums (192/192)** `[VERIFIED]`.
- **Systematic boundary conditions — 109-operation census & negative controls (Section 5):** Across 109 distinct finite binary operations (1,585 training runs), supervised negative controls, and multi-action puzzles (sliding-tile, Lights Out, Sokoban), we prove that hidden-state noise is **not** RL-specific, **not** a universal length-generalizer on arbitrary nonlinear tables, and **not** a substitute for multi-object planning—sharply bounding the dynamical-stability hypothesis `[VERIFIED]`.
- *[Wishlist contribution: Automated multi-seed & higher-dimensional certification (e.g., 256-bit adder / CLRS / Deep Thinking benchmarks) + head-to-head comparison with Deep Thinking Recall/Progressive-Loss and explicit Jacobian regularizers `[WISHLIST -> W1, W2, W4]`.]*

---

## 4. Paper Structure & Figure/Table Architecture (Clean, Zero Bloat)

| Section | Core Job | Visual Anchor (Main Paper Only) |
| :--- | :--- | :--- |
| **1. Introduction** | 4-paragraph spine + contributions | **Figure 1 (Hero Phase Portrait):** The actual 2D hidden-state phase plane of the trained 22-param network showing the 5 certified invariant boxes (`L0`, `L1`, `G00`, `G01`, `G11`), the global box $[-1.00002, 1.00002]^2$, conditional discrete-update arrows, and the linear readout decision boundary (margin 0.1782). |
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

## Revision after first experiments
The abstract now reflects automated census and actual strong Deep Thinking boundary. Remove unsupported priority claim on invariant certification, do not equate hidden noise with unique contraction, and distinguish original 22-param theorem and larger empirical models. Further changes to the intro/claims must follow the [new evidence packet](SELECTED_EVIDENCE.md) and [primary-source audit](analysis/POSITIONING.md).

## Third-cycle narrative correction: reachable execution, not global convergence

The paper's proposed central claim is now a separation of **native correctness**, **arbitrary-state attraction**, and **one-step contraction**. These are different properties. Along the same learned adder transition map, the earlier homogeneous delayed-carry theorem coexists with certified wrong invariant regions. Arbitrary-width native correctness therefore does not require global correct attraction. The Deep Thinking certificate uses a multistep return region despite a strongly expansive single-step Jacobian norm; one-step contraction is not required for the sufficient verification condition. Do not generalize these witnesses into a claim that every reliable learned algorithm is noncontractive.

The next theorem layer extends the native adder beyond one fixed repeated operand pair to correlated, finite trace languages. The Deep Thinking spatial certificate is a distinct **conditional persistence** result, not a universal native-entry proof. Full arbitrary mixed-input addition and arbitrary-length native entry on Deep Thinking remain separate open problems. Paper scope and figure captions must make these distinctions explicit. Method-agnostic training baselines remain central: progressive training is stronger on the registered standard benchmark, so noise is a historical route to the weights, not the thesis.

## Fourth-cycle manuscript scope lock

The full compiled manuscript supersedes the earlier aspirational noise-first blueprint. See [scope lock](SCOPE_LOCK.md), [manuscript](manuscript.pdf), [source audit](SOURCE_AUDIT.md). The final bounded hybrid attempt exposes actual native states outside old homogeneous proof sets; this negative result is in the main text. The manuscript uses exact finite scope instead of extrapolating the mixed carry proof to unrestricted addition, or conditional Deep Thinking persistence to arbitrary native entry.
