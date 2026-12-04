# Paper 1 — Substantial Wishlist of Demonstrated Actions (Best-Paper Roadmap)

This wishlist emerges directly from drafting [NARRATIVE_AND_DRAFT.md](NARRATIVE_AND_DRAFT.md) and asking: **what separates a solid domain-specific circuit paper from a landmark NeurIPS / ICML / Nature-level paper on hybrid neural–classical test-time scaling?**

Every item below is tied to a specific **consequence upgrade** in the Abstract/Introduction, specifies exact baselines and compute scale (up to H100-class runs), and includes the exact publication-grade diagrams needed to make the paper unforgettable.

---

## Part A: Consequence Upgrades (From "CNOT Trick" to "Universal Law of Hybrid Inference")

### W1 — The Cross-Domain Positive Triad (Eliminating the "Just One Domain" Critique) `[Multi-H100]`
* **Current narrow claim:** Compile-Before-Select yields a 6.2× neural-call reduction on 8-wire CNOT synthesis with frozen AlphaCNOT.
* **Target general consequence:** *"Inverting Generate–Select–Optimize is a universal test-time scaling law across hybrid neural–classical synthesis whenever a fast, low-variance local optimizer sits downstream of an expensive neural proposer."*
* **Demonstrated actions:**
  1. **Domain 2 — Formal Theorem Proving (Lean 4 Tactic Repair & Minimization) `[H100s]`:** Take `DeepSeek-Prover-V1.5-SFT` (or a 7B Lean prover) on MiniF2F / ProofNet. Compare **64 raw proofs → pick best / verify** vs. **8 proofs → fast deterministic Lean tactic normalizer/repairer (`simp`/`omega`/`aesop` local pass) → select**. Measure exact pass@k, proof length, and total GPU-token + Lean-verifier wall time.
  2. **Domain 3 — Compiler / Logic Superoptimization (LLVM / Triton / ABC AIG Rewriting) `[H100s]`:** Sample $K=8$ vs. $N=64$ candidate programs/circuits from a code LLM or neural synthesizer, apply a fast deterministic classical optimizer (`abc -c "resyn2"` for logic synthesis, or `opt -O3` / Triton autotune for GPU kernels), and measure verified quality vs. total neural + compiler wall time.
* **What this unlocks:** Moves Paper 1 from a quantum-circuit paper to a **general ML test-time compute law** alongside Best-of-$N$ and *AlphaDev*.

### W2 — The Analytical Break-Even Theorem & Universal Phase Diagram `[CPU / Theory]`
* **Current narrow claim:** Empirical observation that delayed selection works on CNOT, shows rank reversal on clustered TSP, and fails on stochastic SAT.
* **Target general consequence:** *"We derive a predictive quantitative law that tells practitioners **a priori** whether to use Generate–Optimize–Select, Generate–Select–Optimize, or pure classical search."*
* **Demonstrated actions:**
  1. Derive a clean closed-form break-even inequality relating:
     - Cost ratio $r = c_{\text{opt}} / c_{\text{neural}}$
     - Post-optimization rank-inversion rate $\rho = P(\text{compiled rank } 1 \text{ was not raw rank } 1)$
     - Finisher seed variance $\sigma_{\text{opt}}^2$ (capturing why SAT continuation luck breaks selection)
  2. Measure $(r, \rho, \sigma_{\text{opt}}^2)$ across **all domains** (8w CNOT, 9–15w CNOT, Lean 4, ABC/LLVM, clustered TSP, uniform TSP, SATLIB, classical XOR) and validate that the theoretical boundary cleanly separates positive wins from negative controls.

### W3 — Solving the Compiled-Reward Training Paradox: Diversity Autopsy + Best-of-$K$ Portfolio RL `[Multi-H100]`
* **Current narrow claim:** "Training directly on compiled gate count failed to beat the frozen 8-draft portfolio (cause unestablished)."
* **Target general consequence:** *"Standard expected-reward RL fails under downstream compilation because it collapses draft diversity into a single mediocre basin; **Best-of-$K$ Portfolio RL** directly trains a neural proposer to emit high-compressibility, structurally diverse basins."*
* **Demonstrated actions:**
  1. **Forensic autopsy (CPU, 1 day):** Measure pairwise structural diversity, entropy, and post-compilation basin overlap of the archived `compiled_reward` checkpoint vs. frozen AlphaCNOT to establish whether diversity collapse caused the failure.
  2. **Portfolio RL training (`H100s`):** Train a **Best-of-$K$ / Pass@$K$ Portfolio RL** objective (assigning positive advantage to the draft achieving $\min_{k \le K} \text{CompiledCost}(y_k)$ within each group, plus explicit basin-diversity preservation) vs. expected-compiled-cost RL vs. frozen 8-draft portfolio on both AlphaCNOT (8–15 wires) and Domain 2/3 (Lean / ABC).
  3. **Strict gate:** Must beat the frozen 8-draft Compile-Before-Select portfolio at equal end-to-end inference wall time.

### W4 — Scaling Certified Pre-Generation Pruning & Public Compiler Parity `[CPU Cluster + Optional H100 Meta-Pivot]`
* **Current narrow claim:** Missing-control bound beats our transcription of Bu–Fan–Joo on GL(4) and accelerates 6-wire repair and 64-wire layout screening.
* **Target general consequence:** *"Exact algebraic lower bounds act as a zero-regret acceleration layer for both exact synthesis and neural-guided search at practical widths."*
* **Demonstrated actions:**
  1. **Public SOTA benchmark parity (`CPU`, 2 days):** Run public **Qiskit (`synth_cnot_count_full_pmh`)**, **PyZX**, **Rustiq**, and **Patel–Markov–Hayes (PMH)** on the exact locked 100 GL(8) and 108 public 9/12/15-wire matrices (reporting exact gate count + warm/cold wall-clock time).
  2. **Higher-$n$ exact bound scaling (`CPU Cluster`, 1 week):** Benchmark Missing-Control + Bu–Fan–Joo (2024) exact IDA\* / A\* optimality certification on $n = 5, 6, 7, 8$ qubits and on standard **QASMBench / RevLib** benchmarks.
  3. **High-risk bonus — Automated Certified Bound Discovery (`H100s`, separate gate):** Use an LLM + SMT/formal-verifier loop to synthesize *new* sound algebraic lower bounds for topology-constrained CNOT routing (addressing the 28-wire looseness of our hand-derived 4-wire bound), verify soundness formally, and measure real A\* node reduction.

### W5 — Proposer-Sensitivity & Literature Audit `[CPU / 2 Days]`
* **Proposer temperature / beam sweep:** Sweep sampling temperature and top-$p$ on AlphaCNOT (proving the 50-draft baseline didn't lose merely from suboptimal sampling temperature).
* **Primary-source literature audit:** Audit Bu–Fan–Joo (2024), Bataille (2022), Kissinger & Meijer-van de Griend (2020), and Best-of-$N$ / verify-then-select inference scaling so every novelty claim is bulletproof.

---

## Part B: Publication-Grade Figure & Diagram Suite (Exact Specs)

| Figure | Visual Concept | Why It Lands the Paper |
| :--- | :--- | :--- |
| **Figure 1 (Hero Schematic)** | Two-row architectural flow: **Top (Status Quo):** *Generate 50 → Select Raw Shortest → Compile Winner* (`111,379 calls, 18.31 gates`). **Bottom (Ours):** *Certified Lower-Bound Prune → Generate 8 → Compile All → Select Winner* (`17,982 calls, 18.26 gates`), annotated with the real locked matrix #56 witness (`20→20` overtaken by `26→19`). | A reviewer grasps the entire paper in 15 seconds. |
| **Figure 2 (Cross-Domain Pareto Frontiers)** | Multi-panel **Quality vs. Total Compute (Neural Calls / GPU-Seconds)** curves across CNOT (8w & 15w), Lean 4 / ABC (`W1`), and clustered TSP, showing the clean horizontal 6–8× compute shift of Compile-Before-Select. | Visually proves this is a **test-time scaling law**, not a single-point table. |
| **Figure 3 (The Unified Phase Diagram)** | 2D map plotting **Finisher Variance ($\sigma_{\text{opt}}$)** vs. **Rank-Inversion × Cost Leverage ($\rho \cdot c_{\text{gen}}/c_{\text{opt}}$)** with our analytical break-even curve (`W2`). Every tested domain (CNOT, Lean, ABC, TSP-clustered, TSP-uniform, SAT, classical XOR) sits cleanly in its predicted regime. | The single most citable figure in the paper—gives practitioners an actionable rule. |
| **Figure 4 (Certified Pruning & Bound Complementarity)** | (a) Exact GL(4) Venn/bar breakdown (Changed-Wires `1,797` vs. Missing-Control `10,841` vs. BFJ `13,684` vs. Max `15,844`), (b) 6-wire repair & 64-wire neural-step reduction bars (preserving 100% of finalists), (c) 10-wire routing A\* expansion collapse (`713k → 810`). | Unifies the mathematical lower bounds with the neural systems win. |
| **Figure 5 (Failure-Boundary 2×2 Diagnostics)** | (a) SAT 64-seed replay waterfall (9/13 illusions collapsing), (b) TSP overtake trajectory (last place → #1 at move 14) vs. equal-work racing loss, (c) Diversity collapse under expected-compiled RL vs. Best-of-$K$ Portfolio RL (`W3`), (d) CNOT reduction vs. ARM/AMD byte inversion + GFNI hardware dominance. | Proves scientific rigor and preempts every cynical reviewer objection. |

---

## Part C: Execution Roadmap by Compute Tier

| Tier | Items | Compute Needed | Venue Unlocked |
| :--- | :--- | :--- | :--- |
| **Tier 0 (Ship Immediately)** | `W2` (Phase Diagram on existing domains) + `W4.1` (Qiskit/PyZX/PMH column) + `W5` (Temp sweep + Lit audit) + Figures 1, 4, 5 | **CPU only (2–3 days)** | **Quantum / IEEE TCAD / DAC / ICCAD** (complete, airtight paper) |
| **Tier 1 (Main-Track ML Upgrade)** | `W1` (Lean 4 + ABC/LLVM second & third domains) + Figure 2 & full Figure 3 | **Multi-H100 (1–2 weeks)** | **NeurIPS / ICML Main Track** (general hybrid test-time scaling law) |
| **Tier 2 (Best-Paper / Oral Push)** | `W3` (Best-of-$K$ Portfolio RL solving the training paradox) + `W4.2` ($n=5..8$ exact scaling) | **Multi-H100 (2–3 weeks)** | **NeurIPS / ICML Oral / Spotlight** (inference *and* training solved together) |
| **Do NOT Run** | More 8-wire CPU XOR tweaks, small SAT/TSP heuristic racing, or sorting-network retiming. | — | Already cleanly boxed in as negative controls. |

## First execution correction
W2 evidence: [exact break-even expression and counterexample](analysis/THEORY.md), [finite-pool curves](analysis/RESULTS.md). The original three-scalar phase law is insufficient even under equal cost and deterministic finishers. Use joint score distribution and prospective calibration instead; no universal law claim.

W3 initial evidence: [archive diversity autopsy](../../experiments/paper1_portfolio_autopsy_20261203/RESULTS.md) finds no meaningful commutation-class collapse; do not build a diversity bonus on that premise. Focus new portfolio objective on verified best-of-K quality and wall instead, if tested. [Primary-source positioning](analysis/POSITIONING.md).

W4.2 first dimension extension [VERIFIED]: [complete GL5 census](../../experiments/paper1_gl5_bounds_20261203/RESULTS.md) proves 924,180 newly tight optima beyond literal BFJ (23.76→33.00%, no violations over all 9,999,360). Printed BFJ GL5 histogram discrepancy documented; exact distance histogram matches. Next meaningful step is practical higher-n exact-search gain, not additional tiny BFS.

W4.1 [VERIFIED]: [public-library exact comparison](../../experiments/paper1_compiler_parity_20261203/RESULTS.md) exposes classical dominance on aggregate. This is a required headline boundary, not a footnote. [Higher-n exact search proposal](../../experiments/paper1_compiler_parity_20261203/EXACT_HIGHER_N_PROPOSAL.md) is the next controlled search consequence. W3 direct best-of-8 marginal objective [registered and submitted](../../experiments/paper1_portfolio_objective_20261203/PLAN.md); no diversity bonus, fresh heldout and matched mean objective.

W3 [VERIFIED NEGATIVE]: [direct expected best-of-eight objective](../../experiments/paper1_portfolio_objective_20261203/RESULTS.md) on 200 fresh targets, 8 matched arms. Max-marginal objective gives only 383–447 nonzero proposal advantages /8192 (vs ~7500 mean); best K8 18.590 vs frozen18.605, mean rival18.580. No quality gate pass; cull this concrete training objective, keep general selection allocation question.
