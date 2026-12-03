# AlphaCNOT deep council — 2026-12-03

User direction (verbatim): “Go full out on the AlphaCNOT direciton, subagents, critics, bunch of deep, deep experiments, literature culling, etc. etc. the whole nine, council of models discussing it, trying to apply it to new things, etc. see who else's paper we can apply it to, etc. send em off. this is very exciting. we have to get the most alpha about this that we can possibly get. send off subagents. trillium and trillium-cpu available”

Three independent investigators plus root; hypotheses registered in each directory. CPU diagnostics sufficient; no GPU jobs. Actual released checkpoints, exact binary circuit verification; no Gold training. Historical reward/trainer discrepancy explicitly recorded in DECISIONS.md. Model/benchmark source caches external; see per-run manifests. No claim of new SOTA or unprecedented algorithm.

## Living tally
| Lead | Evidence | Disposition |
|---|---|---|
| Exposure vs learning | 538 rare optimal executed moves in expanded Gumbel continuation, none received even 1% teacher target; direct terminal experiment also found positive-advantage rare moves whose probability fell | **Retain as research question**, not a successful method |
| Equivalent representations | Gold5 100/100 exact with full orbit; Gold8 mixed 22.71→18.78 gates at comparable logical network calls; postprocessing control 22.59→18.78 | **Retain practical baseline**, not novelty; known inverse/relabel tricks |
| Independent PPO CNOTRL | 57/168 embedded GL3 roots have q0<.001, q2>.9; one q0=8.57e-119; equivalent frames 168/168 exact | **Retain cross-paper access phenomenon**, simple search solves it |
| Equivariant Clifford local basis | Six exact optima missed by both matched native sampling temperatures, but total 34/64 vs native T1 35/64 | **Retain complementary raw trajectories**, cut overall improvement |
| Informed Gold21 | Hamming-shaped objective prefers observed ten-step path over every nine-step path | **Cut interpretation as failure of historical reward optimization**; historical objective unknown |
| Pure temperature/prefix search | Gold5 ordinary two-prefix + greedy 100/100, fresh 97/100 | **Cut as new method**; powerful baseline |
| Bidirectional actions | Dynamic side choice not better than matched row/column portfolio | **Cut** |
| Broader Gumbel training | Thousands of rare actions sampled, no held-out improvement robust across panels | **Cut intervention** |
| Offline promotion of rare successful moves | Local probabilities rise 2–8×, external fresh accuracy worsens or unchanged | **Cut intervention** |
| True terminal-only T1 vs T4 | T4 finds 3,071 rare optimal moves vs 5, 1,561 positive advantage; median immediate native probability ratio .989, final .705; held-out results mixed | **Cut simple intervention; retain raw counterexample** |

## Evidence
- [Frozen search and raw paths](search/RESULTS.md)
- [Symmetry and dualities](symmetry/RESULTS.md)
- [Larger Gold panels and controls](larger/RESULTS.md)
- [Bidirectional action interface](bidirectional/RESULTS.md)
- [Training and reward audit](training/RESULTS.md)
- [Terminal-only continuation](terminal_rl/PLAN.md), [raw summary](terminal_rl/results.json)
- [Cross-paper transfer and independently checked Clifford circuits](transfer/RESULTS.md)

Most important distinction: reaching an optimal action, assigning it actual positive training credit, increasing its probability, and improving a broadly reusable policy are four separate events. The terminal-only replay removes the MCTS teacher confound: one winning nine-gate path received positive group advantage +1.5865, yet its rare action p fell from 5.06e-6 to 4.09e-6 immediately, then 4.31e-8. This motivates measuring competing gradient effects and whether useful discoveries can become reliably reusable, without teaching exact shortest paths or adding human intermediate rewards. No claim of learning failure under unlimited compute.

Prior art cull: [Equivariant RL Clifford](https://arxiv.org/abs/2605.10910) uses inverse and qubit equivariance; [PMH](https://arxiv.org/abs/quant-ph/0302002), [bidirectional synthesis](https://arxiv.org/abs/1407.0070) and limited-discrepancy search precede generic representation/restart methods. The Clifford local-frame pilot is complementary, not superior at matched calls.

Gradient decomposition of that exact update: rare token's contribution to the native log-probability descent direction +154.97; rest of same path +8.96; other paths at same root −105.66; other roots −61.68; total −3.40 before Adam. Actual zero-gradient Adam-momentum replay alone yields probability ratio .799, full update .809, isolated token .870. Thus even the local positive-credit event is not independently rewarded in the shared model; momentum and other trajectories counteract it. See terminal_rl/interference.json and interference.py. This is one exact witness, not proof all failures have this explanation.
