# Reduced p-hop induction: local acquisition failure

**No model qualified for the logarithmic-depth comparison.** The small matched seed100 pair learned partial one-hop retrieval, not general repeated hops. Recurrent noise modestly improved one-hop native and same-multiset counterfactual accuracy, but did not improve native p=2–4 or held-out p=8,16. Both models remain near shortcut baselines beyond one hop. No claim of algorithmic parallel doubling, of superiority over the paper, or of failure of perturbation *after* a competent multi-hop checkpoint.

This is a small **terminal-label CE** local feasibility experiment inspired by the p-hop definition and logarithmic-depth construction in [Saunshi et al., ICLR2025](https://arxiv.org/abs/2502.17416). The paper's larger trained models reached near-perfect p=16/32 at n256, with substantially different model/compute and a fixed p task. The actual experimental baseline here is not that paper's checkpoint. See preregistered README for generator, input format, training and gate.

One ordinary/noisy paired seed, 8,964 model parameters, 1,600 updates ×24 examples (38,400 each), six recurrent loops, 5,529,600 node-ticks and 132,710,400 token-pair ticks each. Data streams, initialization and budgets matched; noise only after intermediate loop states, clean evaluation. On Apple ARM64 CPU, torch2.15.0/numpy2.5.5, 1 CPU thread per run (two concurrent runs). Each training run took ~21 seconds.

Exact correct counts out of 128 at 6 loops (training horizon):

| Sequence length | Requested hops | Ordinary | Noise | Ordinary / noise both correct on changed-answer same-multiset pairs | Native iid-conditioned ordinary / noise |
|---:|---:|---:|---:|---:|---:|
| 24 | 1 | 94 | 100 | 82 / 96 | 96 / 109 |
| 24 | 2 | 34 | 31 | 7 / 8 | 44 / 37 |
| 24 | 3 | 47 | 46 | 3 / 3 | 43 / 42 |
| 24 | 4 | 48 | 45 | 3 / 0 | 34 / 35 |
| 48 | 1 | 62 | 54 | 12 / 5 | — |
| 48 | 2 | 26 | 28 | 2 / 1 | — |
| 48 | 3 | 36 | 41 | 1 / 0 | — |
| 48 | 4 | 28 | 30 | 0 / 0 | — |
| 48 | 8 | 40 | 35 | 0 / 1 | — |
| 96 | 16 | 43 | 40 | 0 / 0 | — |

For reference, p=16 at n96 has histogram-mode shortcut 43/128; p=4 at n24 shortcut 48/128. Whole fixed-loop curves (1–24), first/persistent correction and label/equivariance checks retained. At the paper's reference floor(log2 p)+2 loops, p8 counts 41/128 vs 34/128, p16 43/128 vs 40/128. At last 24 loops p16 43/128 vs 41/128. The zero both-correct p16 count under the counterfactuals is especially diagnostic: these predictions are not genuine multi-hop execution.

The prereg native gate requires >=90% greedy *each* p1..4 at n24 and >=80% counterfactual both-correct; both fail, even at p1. Stop this acquisition configuration rather than escalate indiscriminately. A meaningful future discriminating test would first obtain an independently qualified retrieval or native p-hop model (e.g. actual released strong model if available), then fork with matched perturbation and compare progress vs retention at fixed wider loop budgets. No such fork launched; no RL acquisition branch locally, so there is no terminal-RL result here.

## Verification and cluster status

Two generator/gradient tests passed. `audit.py` reconstructed paired train streams/checksums, audited 7,680 exact labels across 60 model/bank panels with two independent predecessor-evaluation implementations, replayed clean frozen predictions from stored weights bit-for-bit under the original numerical backend, and checked target-changing counterfactuals retain multiset and query. It replays the architecture, not an independent numerical implementation. Raw weights, per-case answers/predictions, counts and logs are in compact results archive. Local path used actual repository; full Trillium source sweep prepared but SSH refused authentication twice (`Permission denied (keyboard-interactive,hostbased)`). No alternate account/host, no cluster job submitted. Local pair is explicitly not a replacement for the registered 3-seed CE/RL sweep. Given native acquisition failure, that sweep should be reconsidered before spending further compute; no additional run launched here.
