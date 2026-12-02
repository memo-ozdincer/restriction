# Universal Transformer council — 2026-12-02

## Question and critique before outcomes

User asked for independent council suggestions/critiques and small Trillium CPU pilots on looped Transformers, expanding on the preceding candidate experiments. Main question: can generic perturbations improve the reusable execution of computations when attention must discover its own communication patterns? Do not equate knowledge of a primitive with mastery of an interpreter, or stable readout with computation. No intermediate targets, paths, oracle halting or depth labels in primary terminal RL endpoints; explicit terminal-label qualification/warmup is separately identified if required. All comparisons must count compute, use paired streams and freeze weights at held-out inference. Native failure is a meaningful negative but not evidence against post-competence stability.

Existing recurrent Transformer addition (8,901 parameters) failed to acquire native whole-word RL (local 10.55% ordinary / 6.42% noisy); global CE mastered width5 but failed at width32. Local CE noise partially extended width but was not reliably exact. Do not repeat that acquisition failure without a discriminating new task.

## Three independent council pilots

- A: `../ut_serialized_pilot`: raw ordered expression tokens, binary nonlinear operations, no supplied dependency edges; syntax-sensitive same-multiset counterfactuals, test depth and length. Hypothesis: generic perturbations encourage interpreter-like composition conditional on native acquisition.
- B: `../ut_reuse_pilot`: noncommuting unary permutations on three symbols; independently test primitive semantics, short mixed strings then deeper compositions, permutation-order counterfactuals and retention. Hypothesis: post-acquisition terminal reward under perturbations improves reuse rather than merely native accuracy.
- C: `../ut_frontier_pilot`: random in-context permutation records and starting key; repeated attention must retrieve and follow pointers without supplied paths. Test tables, hop counts, counterfactual rewiring and inference loops. Hypothesis: stability can transfer to learned content-based routing rather than merely a known message-passing graph.

Root critique: these are deliberately small and not demonstrations of general algorithm discovery. All offer simple statistical alternatives on weak test distributions: bag shortcuts (A), group memorization/commutation shortcuts (B), and cycle/record lookup shortcuts (C). Counterfactuals and per-depth testing are decisive. A stable wrong answer is not success. Test all seeds, do not pick the best loop per example or classify a single positive seed as a method. A fair distinction from earlier work requires outcome-only RL versus terminal-label controls, fixed vs random training horizon at matched work, and unassisted inference. For computational complexity, attention pair ticks as well as token ticks matter; actual FLOPs/wall time may differ across architectures. The original Universal Transformer is not reproduced exactly: these are shared-block pilot variants, without learned adaptive halting unless explicitly stated.

## Related work checked before launches

- [Universal Transformers](https://arxiv.org/abs/1807.03819): shared self-attention recurrence and adaptive halting, algorithmic/program execution evaluation; recurrence/extrapolation alone is not novel.
- [Loop, Think, & Generalize](https://arxiv.org/abs/2604.07822): systematic and depth extrapolation, variable recurrence, overthinking; Appendix K demonstrates a suffix shortcut and uses permutation relations to prevent it. In-context regenerated tables differ from parametric relation retrieval, but strong overlap.
- [Learning to Compute Is Not Learning to Retain or Reuse](https://arxiv.org/abs/2610.19768): Mealy machine tests with simulator-based intermediate supervision and state interventions, discovers readout/reuse gap. Retention versus reusability distinction is not novel; testing outcome-only fork and perturbation is narrower.
- [STARS](https://arxiv.org/abs/2605.26733): Jacobian spectral-radius penalty and randomized loops, fixed-point stability; a generic stability claim is not novel.
- [Extrapolation Without Overthinking](https://arxiv.org/abs/2202.05826): input recall and progressive training; a strong comparator for future positive pilots.

## Operations

Trillium login/account checked, `def-zhijing` valid, no jobs initially. Legacy Lean preflight missing local GPU/Ray/Lean scratch paths (not relevant to these isolated CPU synthetic experiments). Each agent controls its own isolated run directory and writes an experiment-specific hypothesis/implementation prior to scheduling; root handles aggregate review and publishing. No claim of novelty from the checked abstracts/selected full text. No external messages sent.
