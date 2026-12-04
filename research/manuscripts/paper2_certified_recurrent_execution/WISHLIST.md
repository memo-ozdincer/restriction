# Paper 2 — Substantial Wishlist of Demonstrated Actions (Best-Paper Roadmap)

This wishlist emerges directly from drafting [NARRATIVE_AND_DRAFT.md](NARRATIVE_AND_DRAFT.md) and asking: **what separates a cute 22-parameter NAND certificate from a landmark NeurIPS / ICLR / ICML paper on formally certified length generalization and recurrent dynamical stability?**

Every item below directly upgrades a narrow claim in the Abstract/Introduction into a sweeping, verifiable consequence, specifies exact scale (including H100-class Looped Transformer runs), and defines the publication-grade visual suite.

---

## Part A: Consequence Upgrades (From "One 22-Param NAND Net" to "Certified Neural Execution Paradigm")

### W1 — Generalizing Formal Certification Beyond 2D & Beyond Supplied DAGs `[CPU Cluster + Single GPU]`
* **Current narrow claim:** We certify *one* archived 22-parameter, 2D NAND network (`seed42`) on supplied acyclic NAND DAGs in $15 + 5D$ ticks.
* **Target general consequence:** *"Invariant-region certification is a general, automated verification paradigm for learned recurrent algorithms—scaling across seeds, higher hidden dimensions, and tasks where the computation graph is **not** supplied."*
* **Demonstrated actions:**
  1. **W1a — Automated Multi-Seed & Higher-Dimensional Verifier (`CPU Cluster`):** Build an automated invariant-box / zonotope synthesizer + exact rational checker (inspired by IBP / $\alpha,\beta$-CROWN, extended to inductive $D \to \infty$ depth) and run it across **all trained seeds** and widths $H \in \{2, 4, 8, 16, 32\}$. Report the exact **certification rate** (% of extrapolating models that admit a formal $a + bD$ proof) vs. hidden dimension.
  2. **W1b — Certifying Non-Supplied-Graph Algorithms (`1 GPU + CPU`):** Prove the first **exact, arbitrary-length formal execution certificates** on unmodified trained recurrent networks where *no computation graph is handed to the network*:
     - **5-bit → $\infty$-bit Full-Word Ripple/Carry Adder:** Certify exact addition for *all* bit-widths $W \ge 1$ in $O(W)$ ticks.
     - **Prefix-Sum / Parity-with-Reset** (the canonical *Deep Thinking* benchmark): Certify exact execution for *all* sequence lengths $L \ge 1$.
     - **1D/2D Shortest-Path / Maze Flood-Fill:** Certify exact finite-time convergence on arbitrary graph diameter $D$.
* **What this unlocks:** Completely annihilates the two most lethal reviewer attacks (*"it's just one cherry-picked 22-param seed"* and *"it's just executing a pre-wired NAND gate"*).

### W2 — Head-to-Head on Standard Community Benchmarks vs. SOTA Length Generalization `[Single / Multi-GPU]`
* **Current narrow claim:** Tested on custom NumPy NAND circuits, 5-bit addition, and 109 random binary tables.
* **Target general consequence:** *"Hidden-state noise matches or surpasses established length-generalization methods on standard community benchmarks—and uniquely produces **formally certifiable** invariant basins."*
* **Demonstrated actions:**
  1. Run a matched-compute 5-arm showdown on **Deep Thinking** benchmarks (**Prefix Sums**, **Mazes**, **Chess Puzzles**; Schwarzschild et al. 2021 / Bansal et al. 2022) and **CLRS Algorithmic Reasoning** (**BFS**, **Bellman-Ford**, **Insertion Sort**):
     - **Arm 1:** Ordinary recurrent training
     - **Arm 2:** **Deep Thinking** (Recall + Progressive Loss)
     - **Arm 3:** **Hidden-State Noise** (ours)
     - **Arm 4:** **Explicit Local Jacobian / Contraction Regularizer**
     - **Arm 5:** **Deep Thinking + Hidden-State Noise** (testing synergy)
  2. Measure **both** OOD extrapolation accuracy (up to 16×–64× training size) **and** formal certifiability / basin-of-attraction radius. Answer the sharp scientific question: *Does Progressive Loss also create certifiable invariant regions, or does noise uniquely carve out finite-radius attractors?*

### W3 — Scaling to Looped Transformers (50M–300M Params): Bridging Theory to Frontier Reasoning `[Multi-H100]`
* **Current narrow claim:** Restricted to tiny tanh RNNs.
* **Target general consequence:** *"Calibrated inter-loop latent noise induces measurable self-correcting basins in real **Looped Transformers**, preventing manifold drift at 16×–64× test-time loop depth without full-vocabulary decoding."*
* **Demonstrated actions (joint with Frontier Tier 1B `L-1`/`L-2`):**
  1. Train **50M–300M parameter Looped Transformers** (parameter-shared recurrent depth, Huginn/Ouro-style) on multi-hop compositional state-tracking, variable-binding, and arithmetic benchmarks (train at $\le 4$ loops; evaluate at $16\times, 32\times, 64\times$ loops) on H100s.
  2. Compare: Ordinary looped training vs. **Calibrated Inter-Loop Gaussian/Bounded Noise** vs. **Soft-Codebook / Split-Stream Anchoring** vs. **Hard Token Decode/Re-encode** (CoT upper bound on stability).
  3. Measure **empirical finite-radius invariance** at scale: inject calibrated latent perturbations mid-loop, track trajectory recovery curves, and measure finite-time Jacobian-product amplification along real trajectories.
* **What this unlocks:** Turns Paper 2 from a small-RNN verification paper into a **frontier Looped Transformer architecture & training paper**.

### W4 — Mechanistic Theory + The Optimizer-Fragility Link `[Theory + 1 GPU]`
* **Current narrow claim:** Invariant boxes are observed empirically; we note they do not imply global contraction and that logit noise also helps on addition.
* **Target general consequence:** *"We prove why hidden-state noise maximizes **on-manifold invariant-box margin** (without requiring global spectral norm $< 1$), and show visually how **optimizer-state drift (F06)** shears straight across the certified box boundary while matched random perturbations stay safely inside."*
* **Demonstrated actions:**
  1. **Margin-Maximization Theorem:** Prove under bounded hidden-state noise $\epsilon \sim \mathcal{U}[-\delta, \delta]^H$ that minimizing terminal loss implicitly lower-bounds the local basin-of-attraction radius on the task-relevant subspace, while permitting expansive/neutral dynamics off-manifold.
  2. **Direct Geometry Link to F06 (`01_optimizer_retention.md`):** On the certified network (and a higher-D adder), track the **exact certified box margin** across 5 zero-gradient AdamW coast steps vs. 16 matched-L2 random weight perturbations. Show quantitatively how stale Adam momentum collapses the invariant box while random perturbations leave the formal certificate intact! *(Bridges Paper 2 directly into Tier 1A!)*

### W5 — Sharp Literature Positioning (`IBP` / `α,β-CROWN` / `RASP` / `Deep Thinking`) `[Writing, 1–2 Days]`
* Clearly distinguish our contribution from:
  - **Adversarial IBP / $\alpha,\beta$-CROWN** (certifies *single-step* input perturbations around a fixed data point, not unbounded-depth $D \to \infty$ symbolic execution).
  - **Neural Lyapunov Control** (certifies continuous ODE equilibria, not discrete compositional DAG/algorithm execution).
  - **RASP / RASP-L** (proves expressivity via hand-compiled weights, not formal verification of *unmodified RL-trained* weights).

---

## Part B: Publication-Grade Figure & Diagram Suite (Exact Specs)

| Figure | Visual Concept | Why It Lands the Paper |
| :--- | :--- | :--- |
| **Figure 1 (Hero Phase Portrait)** | The actual 2D hidden-state phase plane of the trained 22-param network (`seed42`): vector-field streamlines, the global box $[-1.00002, 1.00002]^2$, the **5 exact certified invariant rectangles** (`L0, L1, G00, G01, G11`) colored by output bit, sample trajectories snapping into the boxes from random initializations, and the linear readout boundary with exact margin `0.1782`. | Instantly iconic. Every reader *sees* what "certified neural execution" means in 5 seconds. |
| **Figure 2 (Inductive Proof & Emergent Short-Circuiting)** | Left: Diagram of the $15 + 5D$ depth-induction proof (25 predecessor-region transitions → finite-time entry → permanent invariance). Right: Space-time activation heatmap of a depth-120 NAND circuit showing **emergent short-circuiting** (depth-120 gate settling at tick 3 when a zero child appears). | Connects formal proof to surprising emergent dynamics. |
| **Figure 3 (Non-DAG & Standard Benchmark Extrapolation)** | 3-panel plot: (a) **5-bit → 64/128/256-bit** full-word addition curve (Fixed vs. Noise 0.1 vs. Noise 0.3 vs. Logit), (b) **Deep Thinking** Prefix-Sum & Maze OOD length-scaling curves (`W2`: Noise vs. Recall+Progressive vs. Jacobian vs. Ordinary), (c) **Automated Certification Rate** across widths $H=2..32$ (`W1a`). | Proves generality beyond supplied NAND DAGs and against SOTA baselines. |
| **Figure 4 (Looped Transformer Scale Bridge — H100)** | Multi-loop latent-drift trajectories (distance from valid state manifold across 64 recurrent loops) on a 50M–300M Looped Transformer (`W3`): Ordinary (drifts off-manifold) vs. Inter-Loop Noise (stays in self-correcting basin) vs. Soft-Anchor vs. Hard CoT, plus perturbation-recovery curves. | Anchors the paper firmly at the 2026 frontier of latent reasoning. |
| **Figure 5 (Mechanism Boundaries & Optimizer Fragility)** | Left: **109-Operation Census** (Cardinality 2→32, Ordinary vs. Noise, RL vs. CE) showing exact boundaries where noise works and where arbitrary tables fail. Right: **Certified Box-Margin Collapse** under 5 zero-gradient AdamW steps vs. 16 matched-norm random perturbations (`W4`). | Delivers the honest scientific boundary *and* a jaw-dropping teaser for the Optimizer-Forgetting frontier. |

---

## Part C: Execution Roadmap by Compute Tier

| Tier | Items | Compute Needed | Venue Unlocked |
| :--- | :--- | :--- | :--- |
| **Tier 0 (Workshop / arXiv Note Right Now)** | `W5` (Lit positioning) + **Figure 1** (actual 2D phase portrait from `certificate.json`) + **Figure 2** + **Figure 5a** | **CPU only (1–2 days)** | **ICLR/NeurIPS Workshop or Crisp 6-Page arXiv Note** |
| **Tier 1 (Main-Track NeurIPS / ICLR Paper)** | `W1a` (Automated multi-seed/width certification) + `W1b` (Certify 256-bit adder & Prefix-Sum) + `W2` (Direct *Deep Thinking* & CLRS showdown) + `W4` (Margin theorem + F06 box-collapse plot) | **1–4 GPUs + CPU Cluster (2 weeks)** | **NeurIPS / ICLR / ICML Main Track (Strong Accept / Spotlight)** |
| **Tier 2 (Flagship Frontier Paper)** | `W3` (50M–300M Looped Transformer inter-loop noise + manifold-drift bridge, joint with Tier 1B `L-1`/`L-2`) + **Figure 4** | **Multi-H100 (2–4 weeks)** | **NeurIPS / ICML Oral / Best-Paper Contender** |
| **Do NOT Run** | More 109-table sweeps, 1M-gate NAND demos, or extra toy seeds just to polish existing error bars. | — | Diminishing returns; already frozen in [06_frozen_and_culled.md](../../frontier/06_frozen_and_culled.md). |

## First execution correction
[Prior-art audit and conditional theory caveat](analysis/POSITIONING.md), [actual 2D certified region figure](analysis/certified_regions.pdf). Expected noisy loss alone cannot guarantee a worst-case invariant margin; W4 must specify coverage/geometry or prove actual inclusions. RNN invariant inference and verified recurrent programs have direct precedents.

W1a [VERIFIED] [automated census](../../experiments/paper2_automated_certification_20261203/RESULTS.md): 11/63, 11/26 strict competent, width32 certificate at 1e−4 disturbance. W1b [INCOMPLETE]: adders strong context-conditioned readout/invariance, no finite-entry proof yet; next test actual alternate attractor vs interval wrapping. W2b [VERIFIED NEGATIVE]: [published architecture frozen recovery](../../experiments/paper2_deep_thinking_w2_20261203/frozen_recovery/RESULTS.md) clean model matches or exceeds noisy robustness; do not claim unique stability.

W2a [VERIFIED]: [actual public Deep Thinking from-scratch factorial](../../experiments/paper2_deep_thinking_w2_20261203/RESULTS.md), identical width64 initial architecture and matched active compute. Progressive64/64 exact at512 bits by237 loops, ordinary0/64 and noise2/64; progressive beats noise on every paired 512/1024 root. Eventual performance same, combined progressive+noise nonfinite. Local gain hinge largely inactive; not a refutation of all Jacobian methods. No claim of noise superiority; next breakthrough would be certifying the *strong established* progressive recurrent computation rather than repeatedly tuning noise.

W1b mechanistic advance [VERIFIED]: [wrong invariant regions and exact native-prefix theorem](../../experiments/paper2_automated_certification_20261203/adder_entry_diagnostic/RESULTS.md). All width1–3 configurations for two original 16D adder weights certify forever after35/28 ticks at disturbance1e−5, while actual wrong stable invariant boxes exist outside the native trajectory. This is a major shift from global stability to reachable native transient correctness. Next target width-independent proof, not enumerating more lengths.

## Third-cycle checkpoint

The two selected pushes have yielded meaningful partial arbitrary-width results; see [evidence packet](SELECTED_EVIDENCE.md). Preserve the mathematical distinction: regular-language native correctness on the learned adder, spatially uniform conditional return on Deep Thinking, and a separate native unresolved pre-wave theorem. Neither should be presented as arbitrary mixed-operand or arbitrary-length native full correctness. The paper can make a meaningful method-agnostic verification contribution now. Any next computational expansion needs a registered proof obligation with a credible route around the observed history-merging and traveling-wave barriers, not another scale sweep.

## Scope lock after final sprint

This wishlist is now historical, not a live compute queue. The registered final hybrid addition gate fails with exact native-state counterexamples to reuse of old proof sets; preserve the proven languages. The attention bridge is limited to its actual verified domain; no claim of arbitrary-length Transformer execution. CEGAR fine-tuning is optional future research and was not run. See [scope lock](SCOPE_LOCK.md).
