# W4.1 — strong public parity and a real consequence boundary

**Completed CPU-only. A direct implementation-level absolute neural advantage is falsified on the locked GL8 panel and aggregate public 9/12/15-wire panel. The within-proposer compile-before-select effect survives and also occurs for classical proposers, much more strongly on some panels.** This is valuable for a general selection-allocation paper but forbids presenting the old 6.2× neural-call saving as a classical SOTA win.

## Locked same-host deployment comparison

Actual frozen AlphaCNOT8 actor and historical exact five-wire compiler reused unchanged. On GL8, neural eight frames are the archived first eight. On wider matrices, neural screens fifty outer reductions then executes eight residual neural trajectories. Classical variants use native PyZX Mat2 Gaussian elimination (default blocksize) as full-width direct synthesis, same fifty frame bank; fifty-frame arm compiles only its eight raw-shortest drafts. Common warm compiler and model process, exact same matrix identities and frame banks, single-thread environment variables, method order rotated across panels and reversed on second pass. No tuning, every root solved, both repeated winner paths match bitwise. Warm CPU seconds are whole timed panel including transformations, actual generation, candidate verification and compiled finalist verification; cold setup separate. No GPU.

| Panel | Frozen neural8 gates | Neural8 warm s (two runs) | PyZX8 gates | PyZX8 warm s | PyZX50 → compile top eight gates | PyZX50 → compile top eight warm s |
|---|---:|---|---:|---|---:|---|
| GL8 locked seed191765 (100) | 18.26 | 0.873 / 0.750 | 18.68 | 0.383 / 0.383 | **18.02** | **0.623 / 0.620** |
| Public 9 (36) | **15.917** | 0.374 / 0.373 | 17.083 | 0.201 / 0.200 | 16.361 | 0.291 / 0.299 |
| Public 12 (36) | 30.056 | 0.569 / 0.567 | 31.750 | 0.339 / 0.342 | **30.028** | 0.497 / 0.500 |
| Public 15 (36) | 50.028 | 0.825 / 0.847 | 50.750 | 0.550 / 0.559 | **47.833** | 0.753 / 0.759 |
| Public 9/12/15 aggregate (108) | 32.000 | 1.769 / 1.786 | 33.194 | 1.090 / 1.101 | **31.407** | **1.541 / 1.558** |

GL8 PyZX50-top8 vs neural yields 38 shorter,40 tied,22 longer; width9 3/20/13; width12 9/18/9; width15 19/14/3. Neural original 17,982 GL8 and 13,631 large logical calls reproduced exactly, as did every historical winner length. Classical candidate counts at PyZX50 are 5,000 and 5,400 respectively; 800 and 864 calls to shared compiler in all three arms. Model calls are a different unit from PyZX solver calls; wall is the common measure. Setup: 0.698s imports of neural/scale source, 0.0186s model load+dummy forward (local warm file cache), 0.696s compiler process table startup, 0.749s build (once). Shared import/dependency environment is NumPy2.4.6, Qiskit2.6.3, PyZX0.10.9, JAX0.10.2, Python3.11.13, local Apple CPU. The two runs are paired timing order checks, not independent performance samples; host load, Python implementation and hardware matter. [Raw outputs and timings](live.json.gz) · [Publication figure](public_parity.pdf).

## Public library comparison: all locked matrices, exact fixed labels

Mean CNOT counts. First50 chooses between the same source-order frames, one best raw candidate per frame for section/block sweeps. Compile-all applies the historical finisher to every retained frame representative. All 208 matrices verified in all six classical arms.

| Classical proposer | Identity default GL8 raw | GL8 8 compiled | GL8 50 raw-shortest then compile | GL8 50 raw-top8 compiled | GL8 50 compiled all | Public 9 / 12 / 15, 50 compiled all |
|---|---:|---:|---:|---:|---:|---|
| Qiskit PMH default | 30.62 | 18.94 | 19.73 | 18.35 | 17.79 | 16.39 / 35.06 / 67.19 |
| Qiskit PMH all block sizes | 30.62 | 18.72 | 19.48 | 18.16 | 17.76 | 15.92 / 33.14 / 62.06 |
| PyZX default | 29.73 | 18.68 | 19.00 | **18.02** | 17.66 | 16.03 / 29.97 / 47.83 |
| PyZX optimized blocksize | 29.73 | 18.72 | 18.97 | 18.06 | 17.70 | 16.08 / 30.00 / 47.06 |
| CliffordOpt 2026 GL greedy | 29.94 | 20.05 | 22.10 | 20.13 | 19.15 | 18.22 / 34.00 / 50.14 |
| CliffordOpt Brugière | 30.94 | 20.23 | 21.35 | 19.57 | 18.78 | 17.36 / 33.83 / 50.94 |

Qiskit all-block arm runs default plus integers1..n, choosing by raw gate count and source order; PyZX optimize=True searches block sizes1..n internally. These stronger arms can have worse final costs than default precisely because raw ranking is not compiled ranking. GL8 PyZX default50 compile-all is 17.66 vs optimized-block17.70; PyZX default50 has 72/100 strict rank inversions beyond **every** tied raw-minimum draft. Qiskit default 79/100, Qiskit all-block74, PyZX optimized66, CliffordOpt GL greedy31, Brugière67. A raw-winner-select comparator cannot find these better compiled candidates. The stronger 50-raw-top8 selection is cheap for classical direct synthesis and often dominates collecting eight; the same does not follow for an expensive neural proposer. This is the proposer-independent paper consequence, not a claim that neural design is inherently more useful.

[Per-method costs, paired comparisons, attempts, time sums and tie-aware rank inversions](summary.json) · [Phase metrics](phase_rows.csv). Per-frame logged seconds are from separate parallel processes, not directly comparable across arms; only the sequential warm live comparison above establishes same-process wall-clock consequence.

## Primary implementations / scope

- Qiskit2.6.2 public [PMH API](https://github.com/Qiskit/qiskit/blob/main/qiskit/synthesis/linear/cnot_synth.py), synth_cnot_count_full_pmh. PMH is not an additional separate independent method: this is its public implementation. [Patel, Markov, Hayes](https://arxiv.org/abs/quant-ph/0302002).
- PyZX0.10.9 native Mat2.to_cnots in [source](https://github.com/zxcalc/pyzx/blob/master/pyzx/linalg.py). CNOTMaker uses opposite control-target orientation relative to our reducer; explicit conversion verified on asymmetric three-wire independent smoke and all actual paths. Full ZX extraction not used: this is native direct reversible linear synthesis.
- [Webster–Koutsioumpas–Browne, Quantum 2026](https://quantum-journal.org/papers/q-2026-09-21-2212/) published [CliffordOpt](https://github.com/m-webster/CliffordOpt/tree/4663db0d38eb1a8bb40d8e91308a75c5a5a9d40c) v2.0.6. synth_GL count mode, greedy vector heuristic defaults hv=hi=ht=hl=1, wMax=1000 (bounded guard); Brugière as separate source method. Inputs transposed to match public row-vector/symplectic convention. Native library check flag verified, QASM independently replayed. Free permutations in published counts can cost SWAPs under fixed input/output ordering; actual returned QASM SWAP expanded to three CNOTs, never trusted library summary counts. Qiskit2.6.3 in isolated CliffordOpt environment. Fixed-label comparison is not a reproduction of general Clifford benchmark.
- Rustiq direct strict CNOT-only API not available in inspected pinned [rustiq-core@81f5755](https://github.com/qiskit-community/rustiq-core/tree/81f5755b8d7ee00e62fe9edb69de011aa04d0de2): synthesis/mod.rs exports Clifford and Pauli networks, experimental linear/greedy_ge.rs unexported and references row_op rather than exported rowop. [Rustiq Python wrapper@4250002](https://github.com/qiskit-community/rustiq/tree/425000222e21a7a28d70a08c75be968f16fd6903) likewise no direct linear API. Broader Clifford/Pauli-network synthesis admits non-CNOT gates and is not the same strict objective. Do not put a fake Rustiq column; alternatively benchmark separate two-qubit-gate count with arbitrary Clifford primitives and full Clifford verification.

## Verification and reproducibility

Four locked panels (100+36+36+36), six public compiler configurations, 51 source frames each incl direct identity. Total 63,648 retained raw frame representatives, 63,648 compiled representatives (**127,296 independent forward replay paths**, exact exhaustive 256-input bit-parallel truth table on width8, independent forward basis check on wider, exact for CNOT-only linear transformations). Zero malformed/incorrect native paths. Internal cost 262,848 synth configurations incl Qiskit repeated section and PyZX private block loops. Qiskit every internal candidate verified; PyZX returns only its own best internally, that path independently verified. Every live winner independently rechecked (1,248 paths), exact neural calls and historical winner lengths match. [Audit](audit.json). All six compiled gzip files retain raw representatives, raw internal section cost counts and compiler outputs. Pre-compilation duplicates gzip files retained locally and can be rebuilt from compiled records. Input source hashes complete; no H100 or scheduler allocation.

Reproduction: see parity.py, postprocess.py, live.py, summarize.py, audit.py and figure.py. Existing /tmp/alpha-qiskit and /tmp/consequence-pyzx environments used for Qiskit and PyZX, new /tmp/paper1-cliffordopt-env isolated for cloned published CliffordOpt pinned SHA above and live same-process timing. Environment inventory, hardware, install outputs, input hashes and result hashes provided. Preflight original Lean dependencies irrelevant to separate CNOT exact experiment.

**Paper decision:** W4.1 decisive first public parity gate complete, but manuscript not ready for a neural-efficiency headline. Within-proposer old 6.2× call saving remains correct. General rank-inversion/finisher allocation should be evaluated across richer domains, conditional on beating strong whole-task classical methods before claiming absolute scaling. W3 portfolio-RL and W1 cross-domain require strong cheap candidate baselines like this, not PMH identity alone.
