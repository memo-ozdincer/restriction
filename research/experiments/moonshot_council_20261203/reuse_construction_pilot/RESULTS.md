# Reusing a real learned construction primitive on larger native tasks

2026-12-03. **Actual narrow transfer succeeds; global moonshot fails.** A frozen released eight-wire AlphaCNOT policy solved every local synthesis task necessary to construct exact circuits on fresh 16-, 32-, and 64-wire targets. Its local circuits are substantially shorter than classical local PMH and vector heuristics. The global externally supplied block scheduler incurs such large unavoidable overhead, however, that a recent ordinary global vector heuristic decisively beats the entire construction at n32 and64. This is an informative construction analogue of our pointer/cyclic-operation canonical-interface observations: better local computational ability does not imply useful global orchestration. No model updates, no oracle training, no new superior optimizer claim.

## Three hypotheses and culls

1. Learned GL4 primitive global block composition: exact lookup over20,160 states trivial substitute. Since all local invertible-block solvers perform the same row transform, exact local solver dominates local gate count. Cut without compute.
2. Learned sorting merge/prefix composition toward depth12 n28: strong classical Wang prefix stacking/SAT and our exact fixed-prefix8 obstruction rule out simple late local completion. Learning small exact truth table not new. Cut until actual distinct earlier prefix.
3. **Actual eight-wire native learned combinatorial construction skill** reused on much larger targets. Unlike GL4, exact GL8 lookup impractical (~5.35e18 elements), so meaningful compare against classical local combinatorial solvers. This is the pilot executed, described in registered PLAN.md. No hint of minimum global length, no supplied reference circuits, no process label. Existing frozen model is not trained by this project.

## Protocol and exact validity

Public [AlphaCNOT](https://arxiv.org/abs/2604.13812) release pin d7107c5b3aee45b0d807260dca3f27dcb3b9a6a3; strict independent Safe checkpoint decoder from previous project audit, actual identity-mixed8 weights; source/config/model SHA embedded in results.json. No arbitrary external source execution. Fresh matrix seed283012, uniformly random binary matrices rejection-tested for invertibility, 32 each at n16/32/64; 100 author Gold8 calibration. None of the bigger targets was an input to released fixed-width n8 model. Larger inputs processed by explicit public scheduler.

From original matrix for each 8-column block choose first deterministic independent remaining rows, use actual SWAP-as-three-CNOT to place pivot rows; expose invertible 8×8 local parity block in the model's ordinary native input format. Run four fixed algebraic frames identity, inverse, transpose, inverse-transpose (no row relabel in this local menu); every valid model-owned sequence exact local replay on all256 inputs and backtranslation. Choose shortest successful local circuit, map indices to actual global rows. Every valid local inverse generates **the same composite transform on the entire current global matrix**; verified equality of transformed matrices for learned and classical local primitives, not just projected agreement. Dedup lower rows with identical block patterns, clear other rows via pivot units, next block. Earlier pivot columns remain exact. Classical local four-frame PMH and same scheduler control all operations outside primitive. If all four model frames fail, whole learned circuit counts as failure, no hidden fallback. The classical state is maintained separately to enumerate further blocks.

All resulting native circuits exact independent **basis-column** replay over GF2, which certifies every possible binary vector because all gates are linear; Gold8 also full exhaustive inputs. No claim of global optimality. Count every CNOT, including SWAP as3, no free wire permutations or ancestor peeking. Actual learned network decisions and failed option calls counted; cache hits also logical calls. Larger solver external scheduler not learnt; this demonstrates portability of native local competence conditional on scheduler, not neural discovery of arbitrary global algorithm.

## Primary results

All196 full circuits solved, including all96 fresh bigger targets; all448 required local blocks at bigger widths solved by at least one frame, despite46 individual local frame failures. 98.0% (439/448) local blocks strictly shorter than classical local four-frame PMH. Gate counts below means all targets (no success filtering).

| Width / instances | Learned composed | Same scheduler + local PMH4 | Same scheduler + local vector4 | Direct Gaussian | Direct global PMH50 | Direct global vector4 |
|---|---:|---:|---:|---:|---:|---:|
|8 / 100 Gold|20.42|26.54|29.09|34.56|22.75|29.09|
|16 /32|109.25|123.09|127.97|133.34|147.31|**98.00**|
|32 /32|478.72|503.84|514.16|530.34|810.47|**328.47**|
|64 /32|1940.72|1991.44|2008.47|2078.81|3286.31|**1116.31**|

The learned local primitive improves whole deterministic-schedule length on every fresh root relative to either local PMH1/4 or local vector4. This is **actual learned primitive transfer with nontrivial local synthesis**, unlike perfect finite lookup. It is not from-scratch width generalization of policy input representation. Direct global PMH50 beat by all96 learned artifacts, but shared deterministic schedule alone explains most of that large apparent advantage. Direct vector heuristic wins on94/96 larger roots (30/32 n16, all64 n32/64). Learned wins only two n16 roots. Qiskit explicit section-size tuning across four frames (2–8, and16 option n64) remains weaker, mean154.97/796.28/3292.31. No claim these are best possible classical circuits; stronger classical already enough to kill superiority.

The direct vector comparator is an independent C++ implementation of primary [Webster et al. Heuristic and Optimal Synthesis of CNOT and Clifford Circuits](https://arxiv.org/abs/2503.14660v3), Sept2026, source pin4663db0d38eb1a8bb40d8e91308a75c5a5a9d40c [code](https://github.com/m-webster/CliffordOpt). Their actual standard greedy compares sorted joint row/column and inverse counts, restricting candidates to support overlap; our implementation uses exact bitsets and same lexicographic histogram comparison, row rather than column reduction (equivalent transposed presentation), four fixed frames. Their reported permutation endpoint may count permutation as free; we explicitly correct with charged3-CNOT SWAP, preserve exact fixed identity. Finite caps (10000 gates, stale >2n+100, immediate 2-cycle) did not prevent at least one success on any root. This is a substantial conventional comparator not exact official published timing reproduction. We do not claim SOTA beyond measured baselines.

## The important raw result: even a perfect free primitive cannot fix the global scheduler

| Width | Mean block scheduler overhead (excluding every primitive gate) | Fraction of learned full circuit | Cases where overhead alone exceeds verified direct global vector circuit |
|---|---:|---:|---:|
|16|68.03|62.27%|0/32|
|32|395.66|82.65%|32/32|
|64|1773.84|91.40%|32/32|

**Fresh n32 root28 raw artifact**, all four native 8×8 blocks learned cheap relative to PMH:

| Block column | Swap CNOT | Clear/dedup CNOT | Learned local CNOT | Local PMH4 CNOT |
|---:|---:|---:|---:|---:|
|0|3|82|22|26|
|8|3|109|21|29|
|16|9|111|23|31|
|24|0|104|21|25|
|Total|15|406|87|111|

Learned all four local circuits cost24 fewer CNOT than PMH. Yet full circuit508 vs same schedule classical532 vs direct global vector **315**. Overhead alone421 exceeds valid vector circuit, so hypothetical zero-cost local macro cannot rescue this schedule. This is not a failure to execute primitive, nor missing local competence.

**Fresh n64 root6**: learned local gates [20,22,21,23,22,23,20,21] vs local PMH [29,32,30,27,30,28,26,25]. All8 learned cheaper. Actual shared overhead1850, learned full2022, local PMH2077, direct vector1110. Full original matrices, native frame trajectories, gate sequences and independent verifier accessible in raw32.json.gz/raw64.json.gz and strong counterparts. Raw witness and all derived counts in derived.json.

The mechanism is clear mathematically: strict block normalization commits to the same full row transform regardless how local inverse is computed; the costly sequence of clearing off-block entries is outside learned control. There is no magic available from improving this primitive once scheduler dominates. This is stronger than a statistical mean; an auditable exact floor on the chosen procedure. A future global choice must itself be trainable/explorable under original terminal verifier, not a human-defined decomposition. We have no evidence for such a method yet. **Cut fixed block-scheduler composition as a superior optimizer.** Retain local portability and a concrete example of global bottleneck.

## Compute and provenance

Local Mac CPU only, no Slurm job or GPU. Frozen policy logical forward calls at n8/16/32/64 =8,937/5,780/11,509/23,021; unique cached forward count8,375/5,528/11,025/22,084. Batch forward wall time .285/.208/.472/.777s respectively, shared scheduler+verification not included. Actual complete primary wall time1.35/1.64/7.60/47.80s; includes exhaustive strong classical portfolio comparisons, separately recorded. Vector direct C++ forward search time .009/.037/.838/17.75s, gate candidates163,412 /1,027,988 /17,764,340 /273,577,624. The longer width64 classical search yields vastly lower circuit cost; **not an equal-quality speedup comparison**. Local vector very fast (<.02s per full panel), gives worse local gates but no evidence that learned method beats strong classical whole construction. No direct larger neural baseline measured, so no 10x neural speedup claim.

Qiskit2.6.2 local env /tmp/alpha-qiskit/bin/python, NumPy2.4.6, clang++ C++17. Reproduce python run.py (requires actual prior public model source clone), clang++ -O3 -std=c++17 vector_greedy.cpp -o /tmp/reuse-vector-greedy, python strong_controls.py. All raw compressed matrices and full native circuits, logs, plans and SHA256SUMS preserved in this directory. Strong controls registered after preliminary positive dispatch and before additional compute. No further scaling proposed.
