# Preliminary W5 literature audit

Directly relevant primary sources:
- [Patel, Markov & Hayes, Optimal Synthesis of Linear Reversible Circuits](https://web.eecs.umich.edu/~imarkov/pubs/misc/iwls04-cnot.pdf): asymptotically efficient linear reversible synthesis baseline; PMH is required, not ordinary Gaussian elimination alone.
- [Bu, Fan & Joo, 2024](https://arxiv.org/abs/2408.07898): polynomial-time CNOT lower bound with exact optima on 67.7% of GL4 and 23.1% of GL5. Correct comparison of existing published result requires matching orientation and fixed-label semantics; historical repo reproduces GL4 histogram.
- [Kissinger & Meijer van de Griend, 2020](https://doi.org/10.26421/QIC20.7-8-4): topology-constrained CNOT routing via Steiner tree constrained elimination. Distinguish fixed ordered routing bound from free reordering or synthesis.
- [Bravyi, Shaydulin, Hu & Maslov, Quantum 2021](https://quantum-journal.org/papers/q-2021-11-16-580/): Clifford template matching and optimization with local gate transformations. Small-window circuit refinement is established, not novel in itself.
- [Bravyi, Latone & Maslov, 2022](https://arxiv.org/abs/2012.06074): implicit database-based exact optimal Clifford synthesis up to six qubits; not identical CNOT-only objective.

Do not claim first classical postprocessing of neural drafts, first best-of-N selection by final verifier or first lower bound on CNOT count. Distinctive claim to substantiate is a **cost-accounted scheduling advantage** exploiting the gap between raw and final quality under a particular expensive proposer/fast finisher, and a verified admissible pre-screen for that search. Novelty of missing-control algebra separately requires full prior-art audit, not abstract-only matching. W2 proves the scalar wishlist boundary is insufficient; full predictive law needs joint-score structure and finisher repeat data. This note is preliminary, not complete literature clearance.
