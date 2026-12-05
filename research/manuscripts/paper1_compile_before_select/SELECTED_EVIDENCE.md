# Paper 1 — Selected Evidence Packet (historical checkpoint v1)

This packet is preserved as baseline provenance. For active paper ownership, see [1A ledger](EVIDENCE_LEDGER.md) and [1B routing ledger](../paper1b_jit_qubit_routing/EVIDENCE_LEDGER.md). F32 routing is now 1B, not an active 1A contribution.

Only the **high-signal, exhaustively verified** results that directly anchor a claim in [NARRATIVE_AND_DRAFT.md](NARRATIVE_AND_DRAFT.md). Every excluded experiment stays in the repo archive; do not dump uncurated runs into the manuscript.

---

## Evidence 1 — Locked 8-Wire Compile-Before-Select (Main Table 1A)
* **Source:** [COMPUTATIONAL_CONSEQUENCES_2026-12-03.md](../../COMPUTATIONAL_CONSEQUENCES_2026-12-03.md) · [consequence_circuit/README.md](../../experiments/consequence_circuit/README.md) · [consequence_critique/README.md](../../experiments/consequence_critique/README.md)
* **Verification:** 100 previously unused invertible GL(8) matrices; every returned circuit verified on all $2^8 = 256$ binary input assignments; frozen AlphaCNOT weights; all gates charged.

| Inference Strategy | Mean CNOT Gates | Model Calls | Warm CPU (s, all 100) |
| :--- | ---: | ---: | ---: |
| 50 proposals, select raw shortest | 18.83 | 111,379 | 11.10 |
| 50 proposals, compile raw winner only | 18.31 | 111,379 | 10.24 |
| 8 proposals, compile raw winner only | 18.90 | 17,982 | 1.52 |
| **8 proposals, compile ALL then select** | **18.26** | **17,982** | **2.17** *(3.60 cold)* |

* **Concrete Witness:** Locked matrix #56 — raw shortest (20 gates) stays 20 after compilation; a 26-gate draft compiles down to **19 gates**. Across **35/100** targets, compiling even *all* tied raw-shortest drafts misses the best compiled candidate. On **19/100** targets, every winning draft started ≥2 gates longer.
* **What it proves / does NOT prove:** Proves **6.2× fewer model calls** at matched compiled quality relative to this frozen decoder. Does *not* prove global CNOT optimality or superiority over an unbounded classical PMH portfolio.

---

## Evidence 2 — Larger Circuit Screening (9 / 12 / 15 Wires, Main Table 1B)
* **Source:** [SELECTION_TRANSFER_2026-12-03.md](../../SELECTION_TRANSFER_2026-12-03.md) · [selection_scale/README.md](../../experiments/selection_scale/README.md) · [selection_review/README.md](../../experiments/selection_review/README.md)
* **Verification:** 108 public 9/12/15-wire maps + 72 fresh dense maps; 23,723 paths independently replayed; all outer gates and failed rollouts charged.
* **Headline:** Screening outer reduction cost and spending 8 neural proposals on the cheapest layouts yields **32.00 gates at 13,631 model calls** vs. 50 neural proposals compiling the 8 raw-shortest finalists at **31.93 gates and 81,511 calls** (94/108 ties; 6× call reduction). On 72 dense maps: **50.32 vs. 49.96 gates** at ~1/6th the calls.
* **Boundary:** Frozen neural model solves only the 8-wire residual; outer screening is a heuristic cost screen, not a certified bound on final compiled size.

---

## Evidence 3 — Missing-Control Lower Bound & Certified Pruning (Main Table 2A)
* **Source:** [SELECTION_CONSEQUENCES_2026-12-03.md](../../SELECTION_CONSEQUENCES_2026-12-03.md) · [selection_safe_prune/README.md](../../experiments/selection_safe_prune/README.md) · [selection_applications/README.md](../../experiments/selection_applications/README.md)
* **Verification:** Exhaustive census of all **20,160** invertible 4-wire matrices (GL(4, $\mathbb{F}_2$)); single-orientation Bu–Fan–Joo transcription matches arXiv:2408.07898 histogram cell-for-cell; exact reversal symmetry proved in [REVERSAL.md](../../experiments/selection_safe_prune/REVERSAL.md).

| Metric / Workload | Baseline | With Missing-Control Bound | Exact Preservation |
| :--- | :--- | :--- | :--- |
| **GL(4) exact optima certified (/20,160)** | 1,797 (changed-wires) / 13,684 (BFJ) | **15,844** (+2,160 new exact optima) | 0 bound violations |
| **6-wire exact repair (773 drafts, len ≤ 8)** | 2.37–2.89s (changed-wires) / 0.294–0.299s (cached BFJ) | **0.0570–0.0574s** (kernel) / **0.085–0.086s** (end-to-end) | 773/773 identical circuits |
| **6-wire post-5-wire polish (mean gates)** | 18.37 gates (repeated 5-wire) | **18.09 gates** | Verified exact |
| **64-wire layout screening (3 maps)** | 3,294 (full) / 1,419 (changed-wires) model steps | **1,087** model steps (**3.0× fewer**) | 24/24 finalists identical |

* **Boundary:** Unit-cost CNOTs, fixed wire labels, all-to-all connectivity, no ancillas; 64-wire guarantee preserves the raw-ranked top-8 selection rule, not global compiled optimality.

---

## Evidence 4 — Exact 4-Wire Projected Routing Bound (Main Table 2B)
* **Source:** [COMPUTATIONAL_CONSEQUENCES_2026-12-03.md](../../COMPUTATIONAL_CONSEQUENCES_2026-12-03.md) · [consequence_routing/README.md](../../experiments/consequence_routing/README.md)
* **Headline:** On the public QASMBench 10-wire line adder (fixed-order optimum = **21 swaps**), fractional pair-disjoint 4-wire projections cut exact A\* expansions from **713,309 → 810** (880×; greedy disjoint = 34,501; integral disjoint = 4,363). On the SAT circuit: **97,906 → 25,345**.
* **Honest Scaling Limit:** At 28 wires, certified bound loosens to **65** vs. a verified 332-swap ordered route (and Qiskit SABRE achieves 166 swaps by reordering independent gates).

---

## Evidence 5 — The Four Boundary Controls (Figure 3: When Delayed Selection Fails)
1. **Stochastic Finisher Variance — SAT Replay (F30):** On 13 SATLIB formulas where a worse raw assignment beat all raw minima in a single run, replaying **64 fresh continuation seeds** reversed 9/13 winners (**97/832** solutions vs. **131/832** for raw minima). *Lesson: Compile-before-select requires low-variance / deterministic finishers.* ([selection_sat_transfer/README.md](../../experiments/selection_sat_transfer/README.md))
2. **Equal-Work Racing & Classical Rivals — Clustered TSP50 (F30):** With POMO + steepest 2-opt, raw-shortest misses the best finished tour on **22/64 clustered** (6/64 uniform) instances (one last-place tour overtakes at move 14/17). Yet first-move racing loses **8–13** on 128 fresh instances at equal work, and classical **LKH** beats the neural portfolio on average. *Lesson: Rank reversal ≠ net solver superiority.* ([selection_transfer_tours/README.md](../../experiments/selection_transfer_tours/README.md) · [selection_racing_tours/README.md](../../experiments/selection_racing_tours/README.md))
3. **Failure of Naive Compiled-Reward RL (F28):** Direct terminal RL on compiled GL(8) cost failed to beat the frozen 8-draft portfolio despite strong reward contrast (`23→23` advantage −1.134 vs. `25→17` +1.134); first-gate bandit learning also gave no advantage over simple retry on 1,024 targets (1,012 vs. 995 solved). ([compiled_reward/RESULTS.md](../../experiments/consequence_council_20261203/compiled_reward/RESULTS.md) · [selection_training/README.md](../../experiments/selection_training/README.md))
4. **Abstract vs. Hardware Objective Inversion — ARM/AMD/GFNI (F34):** Of 679 CNOT-reducing rewrites, **134 increased ARM instructions** and **229 increased AMD bytes** (60 worsened both). On Trillium AMD CPUs, a generic **GFNI affine kernel** beat the best profiled classical XOR program on **100/100** 8-wire maps at all 3 batch sizes. *Lesson: Select on the true target cost, not an abstract proxy.* ([selection_native/README.md](../../experiments/selection_native/README.md) · [selection_gfni/README.md](../../experiments/selection_gfni/README.md))

## New evidence — Strong public parity changes scope [VERIFIED]

[Same-host exact public comparator](../../experiments/paper1_compiler_parity_20261203/RESULTS.md): PyZX default fifty raw drafts then compile eight achieves 18.02 gates on the locked 100 matrices versus neural8 18.26, faster in both timed orderings (.623/.620s vs .873/.750s). On the 108 public wider panel classical mean31.407 vs neural32.000, 1.54–1.56s vs1.77–1.79s. Hence no claim of absolute neural superiority on these panels. Strict inversion on 72/100 PyZX roots: proposer-independent ranking mechanism. [Figure](../../experiments/paper1_compiler_parity_20261203/public_parity.pdf)

[GL5 complete census](../../experiments/paper1_gl5_bounds_20261203/RESULTS.md): all 9,999,360 matrices, zero bound violations; combined maximum certifies 3,300,218 optima vs literal BFJ 2,376,038, 924,180 additional. Published discrepancy separately retained. This is now stronger mathematical evidence than the earlier GL4-only complementarity.

[Archive diversity autopsy](../../experiments/paper1_portfolio_autopsy_20261203/RESULTS.md) rejects the specific claim of commutation-class collapse under compiled-cost RL. [W2 exact order statistic law](analysis/THEORY.md) proves cost ratio, inversion probability and finisher variance alone insufficient to decide allocation; [data sensitivity curves](analysis/RESULTS.md) quantify joint outcome dependence.

[Expected best-of-K objective](../../experiments/paper1_portfolio_objective_20261203/RESULTS.md) directly optimizes max-compiled score with unbiased leave-one-out baseline on iid sampled trajectories. No registered inference-quality gain on fresh200 vs strongest mean or frozen. No claim that generic diversity collapse or portfolio RL explains the engineering effect.

## Second-cycle consequence upgrades [VERIFIED]

- [Prospective scheduling shared host](../../experiments/paper1_prospective_scheduling_20261203/RESULTS.md) fails feasibility despite quality gain. [Isolated CPU fresh replication](../../experiments/paper1_prospective_scheduling_isolated_20261203/RESULTS.md) meets all three registered budgets, improves over restricted selection by .802/.672/.302 gates; first two winners purely classical. Strong fixed PyZX50-top8 still competitive. Hardware and fresh seed changed, not a causal proof of host-load effect.
- [Exact finished-selection theorem](../../experiments/paper1_postcompile_prune_20261203/THEOREM.md) · [paired live results](../../experiments/paper1_postcompile_prune_20261203/RESULTS.md): same constrained fixed-chunk objective, exact 24/24 finalist sequences, 3162→855 neural and 31572→7728 outer compiler calls, 14.169→7.119s including all preparation and checking, quality +.41% vs unrestricted. Across15 roots +.90%. Raw-top8 unrestricted heuristic remains stronger quality and likely cheaper; no unrestricted exact guarantee.
- [Scope lock](SCOPE_LOCK.md) restricts paper to the supported algorithms/synthesis contributions and explicitly parks unqualified directions.
