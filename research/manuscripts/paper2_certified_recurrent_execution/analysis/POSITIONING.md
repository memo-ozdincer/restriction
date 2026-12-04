# W5/W4 — preliminary positioning and scope correction

Primary-source audit (abstract/author paper access; not exhaustive novelty clearance):
- [Omlin & Giles, 1996](https://pubmed.ncbi.nlm.nih.gov/8624958/), [JACM follow-up](https://clgiles.ist.psu.edu/papers/JACM-1996-stable-encoding-rnn-automata.pdf): constructive stable recurrent finite-state encodings with arbitrary-length guarantees; not a proof that terminal-trained weights automatically learn those encodings.
- [Oliva & Lago-Fernández, 2021](https://arxiv.org/abs/2006.10828): direct empirical predecessor, noisy recurrent activation saturation, stable finite states, long sequence behavior, recovery. Noise → stable state representations is emphatically not a novelty claim.
- [Jacoby, Barrett & Katz, 2020](https://arxiv.org/abs/2004.02462): invariant inference for verification of RNNs. Thus do NOT position invariant induction itself as new or imply prior verification only unrolls fixed feedforward inputs.
- [Cai, Shin & Song, ICLR 2017](https://arxiv.org/abs/1704.06611): recursive neural program interpreters with verification, including addition and sorting.
- [Rodionov & Prokhorenkova, ICML 2025](https://proceedings.mlr.press/v267/rodionov25a.html): discrete/continuous state reasoning with explicit transition supervision and algorithm correctness guarantees.
- [Bansal et al., NeurIPS 2022](https://arxiv.org/abs/2202.05826): recall and progressive training for repeated computation; strong empirical baseline, not a straw fixed-length recurrent net.

Defensible narrower target: independently checked inductive regions of *unmodified terminal-trained continuous weights*, tolerating arbitrary bounded additive perturbations and arbitrary acyclic compositions of supplied operators, plus an automated certification census and a genuinely non-supplied-graph certificate if established. It is about learned numerical computation, not inventing algorithms or proving global contraction.

## W4 theory correction: expected noise loss is not a worst-case margin theorem

Finite mean loss under bounded noise does not imply a uniform valid region. A continuous model can have a wrong-output pocket of arbitrarily small but positive measure within the noise support, giving arbitrarily small expected classification loss but zero guarantee that every perturbation preserves semantics. Also the perturbation distribution during training need not cover every future context, and small local errors compound. Do not promise a universal theorem from expected noisy terminal loss alone. A possible *conditional* theorem uses a certified Lipschitz bound and a quantitative lower bound on sampling density to turn risk into a uniform margin statement, but must explicitly include the geometry, coverage, and loss assumptions; alternatively directly check inductive inclusions. Formal guarantee requires worst-case validation, not empirically high noise recovery. The original 15+5D proof is an inclusion-and-entry result, not a global contraction theorem. Actual FP32 execution remains conditional on the stated platform activation approximation bounds.

## Figure 1

[PDF](certified_regions.pdf) generated from archive checkpoint authenticated against the certificate digest. Each field conditions on fixed child-region centers (one representative pair). The five boxes are the formal objects; plotted finite trajectories are only illustrations. Black inset rectangles are rigorous finite-entry enclosures across all verified predecessor pairings. There is no single unconditional two-dimensional global vector field for this entire DAG.
