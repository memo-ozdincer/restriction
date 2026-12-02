# Serialized mixed-expression pilot — negative, native acquisition failed

All 16 registered endpoints completed (job 3000381, def-zhijing, compute, one 192-CPU node, 39 seconds), 4 forks × four paired suffix conditions. All retrieved result hashes agree. Independent local NumPy implementation of attention, recurrence, readout and a reverse-stack expression verifier replayed primitive, native4, OOD8 and OOD16 banks (including matched pairs) for every endpoint. All greedy and paired counts agree; see audit.json for float probability discrepancies. Generator streams, exact token-/attention-pair ticks, fork weights+Adam hashes, and prefix counters all matched across each pair.

## Results at shared forks

Counts, greedy, independent evaluation.

| Prefix | Seed | Primitive entries /18 | Native 4 leaves /64 | Qualified |
|---|---:|---:|---:|---|
| rl |42| 11 | 28 | no |
| rl |43| 9 | 26 | no |
| ce |42| 18 | 42 | no |
| ce |43| 18 | 29 | no |

## Terminal-RL suffix outcomes

Greedy counts, all endpoints. Native at four loops; OOD at 32 loops. Pair score requires both members correct (same token multiset, different labels).

| Prefix | Seed | Suffix | 4 leaves /64 | 16 leaves /64 | 16-leaf pair both /64 |
|---|---:|---|---:|---:|---:|
| rl | 42 | fixed | 28 | 20 | 0 |
| rl | 42 | noise | 31 | 20 | 0 |
| rl | 42 | horizon | 28 | 20 | 0 |
| rl | 42 | horizon_noise | 26 | 19 | 0 |
| rl | 43 | fixed | 23 | 25 | 0 |
| rl | 43 | noise | 22 | 25 | 0 |
| rl | 43 | horizon | 24 | 25 | 0 |
| rl | 43 | horizon_noise | 24 | 25 | 0 |
| ce | 42 | fixed | 39 | 18 | 2 |
| ce | 42 | noise | 35 | 20 | 1 |
| ce | 42 | horizon | 35 | 20 | 0 |
| ce | 42 | horizon_noise | 42 | 20 | 0 |
| ce | 43 | fixed | 31 | 20 | 0 |
| ce | 43 | noise | 28 | 19 | 0 |
| ce | 43 | horizon | 35 | 18 | 1 |
| ce | 43 | horizon_noise | 34 | 18 | 0 |

Maximum absolute expected-probability discrepancy from independent NumPy replay: 1.76e-06. All 16 endpoints retained; no checkpoint selection.

## Interpretation

No shared prefix satisfied the native competency gate. Terminal CE learns every primitive input pair but cannot reliably evaluate three-/four-leaf mixed expressions under raw prefix serialization. Therefore this does **not** test a post-acquisition noise effect. Neither noise nor horizon randomization rescues OOD performance here. The near-zero paired result is particularly important; raw OOD accuracy around the class-chance baseline provides no evidence of order-sensitive execution.

We will not scale this unchanged configuration. The discriminating follow-up is a length-matched explicit-close-marker syntax vs an inert-marker prefix, with a staged short curriculum and same data/architecture/cost, testing whether parse-boundary acquisition is the bottleneck. The original raw prefix is included as a secondary baseline; only length-matched formats isolate position of syntax marker at equal cost. A successful native fork then permits terminal-RL noise vs fixed continuation. This is an acquisition follow-up, not claimed proof that noise solves parsing.

Full compact JSON records and per-run logs are in `results.tar.gz` (archive.sha256); extract locally to recreate `results/` for replay. All weights included, 16 outputs. Audit code `audit.py`, machine-readable summary `audit.json`, manifests `source.sha256`, `results.sha256`; remote directory `/scratch/memoozd/rrl/ut-serialized-pilot-20261202`.
