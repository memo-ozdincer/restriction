# Frontier research charter: capability geometry and stability–composability

User steering, December 3, 2026. This supersedes narrow interpretation of candidate methods as the research program; it does not overturn registered gates or results. We want original, high-consequence experimental questions derived from raw trajectories. Narrow mechanisms are falsification lenses, not predetermined answers. Preserve negative controls and do not spend compute polishing a rejected mechanism.

## Track A — geometry of algorithmic capability editing

**Question:** How can we directly edit and compose a model's algorithmic capability distribution without destructive interference, and why can removing destructive components unlock solutions not produced by the original trajectory?

F38/F40/F41 are selected causal/geometry witnesses, not a general separation theorem. The useful direction largely acts through the core; its positive-history component and retention projection complement one another on selected pre13. New greedy roots 12525/12526 are a concrete consequence, not proof that they represent separate algorithms. Investigate (i) interference suppression and which concrete capabilities are masked by another update, (ii) compositional internal algorithmic direction arithmetic, (iii) functional-metric optimization rather than coordinate-only updates, and (iv) architectural state/parameter organization that makes useful skills separable before optimization. Asymmetric moment Adam and low-rank gradient projection are merely probes among a broad family of candidate methods. Require prospective checkpoints, disjoint anchors, robust native acquisition/retention and independent task/architecture consequences.

## Track B — stability–composability in latent computation

**Question:** How can a latent reasoner simultaneously compute, hold, compose and revise representations without becoming unable to use a correct representation in a new computational role?

F43 shows early native prefix transport, late completed-answer commitment, and age-incompatible naive rewind, in one released looped model and a specific task. It motivates, but does not establish, a universal stability–composability dilemma or explicit low-dimensional phase clock. A time-homogeneous shared operator can encode phase in its state; a fixed-point data register can remain readable and composable when control is elsewhere. These are hypotheses to discriminate, not logical necessities. Investigate (i) data/control separation, (ii) cross-age representational compatibility and time-translation symmetry, (iii) native operator-level intervention across architectures with real competence, and (iv) raw latent chaining and mid-computation revision with exact unchanged/changed-input tests, competitive direct restart and discrete/soft interface controls. Re-entrant training and reset adapters are narrow experimental probes; the desired outcome is **interruptible stability**, not generic anti-contraction.

Neither track is a claim that all existing methods fail or that established ingredients are novel. Existing work on task vectors, continual learning, functional metrics, recurrent gating, homomorphism, phase/loop control and latent reasoning must be treated as strong alternatives. The experimental consequence determines whether any particular idea advances.

## User's idea-dump, verbatim

> Just so we don't lose sight of whats the bigger picture:
> You are 100% right to call that out. Narrowing Track A to *"an Adam momentum tweak + OGD projection"* or Track B to *"train on mid-loop edits"* **would** seriously contract the scope into territory with heavy prior art (continual learning / OGD / GEM on one side; data-augmented iterative refinement on the other).
>
> Those are useful **fast probes**, not the ceiling of either discovery. Here is what the **genuinely general, first-principles problems** actually are—and the broader family of remedies and paradigms each one opens up.
>
> ---
>
> ### Track A — Beyond an Optimizer Tweak: *The Geometry of Algorithmic Capability Editing*
>
> The narrow reading of your result is *"negative gradients in Adam's momentum cause forgetting."*
> The **deep, general reading** is much more interesting:
>
> > **Inside the computational core of a trained model, acquiring a new algorithmic capability and destroying thousands of existing ones are geometrically entangled by standard updates—yet they are *separable* in parameter space. Even more surprisingly, removing the destructive component doesn't merely preserve old skills; it unlocks *new* solutions (`12525, 12526`) that neither the base model nor the raw trajectory reached.**
>
> That points to **four distinct, much more general directions**—not just a dual-moment optimizer:
>
> 1. **Why Did Orthogonalization *Unlock* Unseen Solutions? (The Interference-Suppression Hypothesis):**
>    Standard continual-learning theory says null-space projection only *preserves* old tasks at some cost to new ones. Your result went the **opposite way** (`10.10% → 11.74%`, +2 brand-new greedy solutions). Why? Likely because destructive updates actively suppress shared algorithmic subroutines, so stripping them **de-interferes** latent skills that were fighting each other. Understanding *that* mechanism is genuinely new—not rehashed OGD.
> 2. **Compositional Algorithmic Task Arithmetic in the Core:**
>    Existing task-vector arithmetic (Ilharco et al.) mostly edits surface style or classification behavior. Your result suggests you can extract **pure internal algorithmic skill directions** (stripped of negative-gradient collateral damage and projected orthogonal to core competence) and **compose / install multiple rare algorithmic capabilities simultaneously**—effectively *programming* a model's capability distribution in weight space.
> 3. **Functional-Metric Optimization (Moving in *Behavior Space*, Not Coordinate Space):**
>    The deeper reason AdamW fails isn't just $\beta_1^-$—it's that coordinate-wise parameter updates are blind to the **functional metric** (which directions perturb 6,000 solved behaviors vs. which directions move the unsolved tail). That opens a whole family of principled remedies beyond dual-moment Adam: **empirical Fisher / K-FAC / Gauss-Newton trust regions**, **spectrally orthogonalized updates (Muon / Stiefel)**, and **functional-nullspace preconditioning**—all testable side-by-side against dual-moment Adam as one baseline among several.
> 4. **Architectural / Representational Separability (Why Are They Entangled at All?):**
>    Instead of only fixing the update rule *after* entanglement occurs, ask the upstream question: what core structure (e.g., sparse routing / MoE / low-rank modular adapters / orthogonalized residual blocks) makes newly acquired algorithms **naturally orthogonal** to existing ones so standard RL doesn't collide with old circuits in the first place?
>
> ---
>
> ### Track B — Beyond "Train on Edits": *The Stability–Composability Dilemma in Latent Computation*
>
> The narrow reading of Kohli is *"the model latches at loop 8, so let's train it on mid-loop edits or bolt on a reset MLP."*
> The **deep, general reading** is a fundamental law of recurrent neural computation:
>
> > **The Stability–Composability Dilemma (the activation-space analog of stability–plasticity):**
> > To preserve a computed answer across arbitrary recurrent steps without drifting, a learned network naturally turns its answer into an **absorbing fixed-point attractor**. The moment a representation becomes an absorbing attractor, it **dies as an intermediate variable**—it can no longer be composed by downstream operations or revised by new evidence.
>
> This applies to **every** continuous latent reasoner (COCONUT, Ouro, Huginn, looped Transformers, diffusion reasoners), not just Kohli. And it opens **four much deeper, general remedies** than just edit-augmentation:
>
> 1. **Control / Data Separation (The von Neumann Principle in Latent Space):**
>    In classical computing, you never signal *"HALT / I am done"* by mutating the value inside a data register—because then no future instruction can read that register. Learned looped Transformers currently **entangle control state ("halted/latched") with data state ("value = 83")** in the exact same residual vector. Designing a **clean separation between latent data representations and latent control/halting state** is a first-principles architectural paradigm, not a task hack.
> 2. **Time-Translation Symmetry (Eliminating Hidden Loop Clocks):**
>    Why did rewinding *only* the answer register to loop 2 fail completely (`0/144`)? Because the model broke **time-translation invariance**—using loop-age drift across the residual stream as an implicit clock so loop-2 and loop-8 vectors no longer live in the same coordinate frame. Enforcing **time-homogeneous recurrent operators** (norm-preserving / stationary-manifold updates where loop $t$ and loop $t+k$ speak the exact same representational language) solves re-entrancy at the root.
> 3. **Operator-Level vs. State-Level Verification (Universal Diagnosis Across Looped LLMs):**
>    Before committing to *any* remedy, test whether **Ouro 1.4B** and **Huginn** exhibit the exact same absorbing-latch pathology under late premise edits and intermediate transplants. Proving that *"raw latent reasoning fails because of absorbing-state phase-locking, not off-manifold drift"* across multiple real looped architectures is itself a major conceptual shift for the field.
> 4. **Latent-Space Backtracking & Compositional Execution (The Payoff):**
>    Any general remedy must be judged by whether it unlocks what discrete Chain-of-Thought does slowly: **chaining arbitrary-depth raw latent intermediates** *and* **revising/backtracking mid-loop when a contradiction or new tool output arrives**, without flushing back to tokens.
>
> ---
>
> ### How to Keep Both Tracks General Without Losing Grounding
> Use the narrow probes (**disjoint-anchor check**, **dual-moment Adam**, **20-minute Kohli clock/attention diagnostic**) purely as **cheap, fast falsification lenses** to tell us *what the geometry actually is*—while keeping the **research question** at the general level:
> * **Track A:** *How do we directly edit and compose a model's algorithmic capability distribution without destructive interference—and why does removing destructive components unlock new capabilities?*
> * **Track B:** *How do we resolve the Stability–Composability Dilemma so a latent reasoner can simultaneously **compute**, **hold**, **compose**, and **revise** representations without absorbing latches?*

## Reality-check reorientation (December 3, 2026)
[Council decision](panel_20261203/REALITY_CHECK_DECISION.md). Flagship B emphasizes dynamic neural algorithms with actual incremental exactness and compute, not presumed common-mode law. Track A capability-basin question remains open; matched portfolio audit does not justify scaling. Functional projection is a possible discriminating probe, not a new dense-optimizer program. Track C deferred until Paper 1 submission. Preserve manuscript scope locks and moratorium on single-checkpoint micro-witnesses.

## Focus lock
[Dynamic reasoning flagship specification](DYNAMIC_REASONING_FLAGSHIP.md): graphs are exact scientific testbed for invalidation rather than a classical-solver race. Sparse executed work and transfer to interruptible looped reasoning under streaming evidence are mandatory. Track A functional-space projection parked; AlphaBound deferred until Paper 1 submission. One timeboxed calibration only; no paper scope expansion.
