# Frozen transfer and skeptical culling, December 3 2026

**Decision:** retain exact shortest-path conditional-access diagnostic and its independent PPO replication as behavioral evidence; **cut** the claim that low-prior shortest paths by themselves establish the need for an original RL mechanism. Ordinary algebraic frames already rescue every independent embedded GL3 state. On all-to-all exact GL5, a small subset genuinely requires non-prefix interventions, but that is an oracle observation, not evidence that the intervention can be learned or is novel. No new training, no GPU, no experiment on a test-set training blocklist.

## Method and reproducibility

See preregistered PLAN.md. All local Mac CPU programs and compact raw records are here. AlphaCNOT public revision `d7107c5b3aee45b0d807260dca3f27dcb3b9a6a3` cloned in /tmp/alpha-cnot-research; CNOTRL revision `ca917d0681e4ab8e9c6aece9e1f55a4cd4b2d619` in /tmp/cnotrl-research. External weights remain in public repositories, not committed here. Checkpoint weights and source hashes are embedded in result JSON. AlphaCNOT graph size is 9,999,360 invertible 5×5 binary matrices. Exact BFS rooted at I or all 120 permutation matrices; action sets are native all-to-all, path L and T topology. Each model has independently trained checkpoint/config; differences across topology or native objective are not causal. All 100 Gold5 and 128 deterministic fresh uniform GL5 roots excluding Gold overlap are given in roots.json; held-out here means independently selected evaluation roots, not proven absent from the original authors' training set.

Let q_k be ideal probability of reaching native terminal in exactly d(s) moves (d exact minimum), with up to k perfect, adaptively chosen gate overrides. A native draw leaving the shortest-path DAG is failure. q_0 sums p(a|s)q_0(s') over distance-decreasing actions. q_k is the max of this same sum with q_k child values and max q_{k-1}(s') among optimal actions. This grants an oracle and is not a deployable inference algorithm. Prefix-only version restricts overrides to first k positions. All scores computed by exact finite DAG recurrence using float64 softmax of float32 logits. Native prior without MCTS; these are not published MCTS scores. Selected witnesses independently scalar-replayed on all 32 inputs. For permutation terminal the final basis vectors were checked to be distinct one-hot and all inputs exact. For CNOTRL every witness and successful translated trajectory scalar-replayed on all 256 inputs.

To reproduce AlphaCNOT, first establish baseline safe decoder and full GL5 distance file /tmp/alpha5_dist.bin via the preceding standard-discovery AlphaCNOT audit; then run python3 run.py (clang++ compiler used). CNOTRL: after run.py, use torch environment for cnotrl_extract.py (weights_only=True, no pickled SB3 metadata or source code execution), compile cnotrl_graph.cpp with clang++ -O3 -std=c++17, run executable /tmp/deep-alpha-transfer/cnotrl-graph with cnotrl-roots.txt and cnotrl-union.txt as input/output under /tmp/deep-alpha-transfer, run python3 cnotrl.py, cnotrl_rollouts.py, cnotrl_frames.py. The registered GL3 root order is preserved by extraction from archived results. Torch-vs-NumPy float32 logit crosscheck max difference 7.63e-5, exact reverse radius-three graph 52,277 states, full shortest-path union 168. Temporary distances, compiled binaries, weight conversion, source clones not in Git. Metadata exception (topology checkpoint omitted training_protocol) corrected to record null; no scientific parameter change.

## 1. Topology and objective changed

Results per native model and population. q0/q1/q2 are averages across individual matrices. Rare2 means q0 < .001 and q2 > .9. Among Rare2, PreFail is number prefix-only q2 < .9, OneFail is number q1 < .9, TempFail is number native T=4 q0 < .01. Raw JSON also includes T=2, uniform, q3 and validated selected witnesses.

|Topology/goal/model|Population|q0|q1|q2|Rare2|PreFail|OneFail|TempFail|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|ALL identity mix|Gold100|.734|.977|1.000|4|0|0|1|
|ALL identity mix|fresh128|.764|.981|1.000|5|1|3|3|
|ALL identity informed|Gold100|.651|.961|.996|21|0|5|7|
|ALL identity informed|fresh128|.656|.923|.996|20|2|7|12|
|L identity|Gold100|.757|.941|.988|1|0|0|0|
|L identity|fresh128|.770|.955|.990|3|0|2|0|
|T identity|Gold100|.751|.958|.995|2|0|2|0|
|T identity|fresh128|.729|.957|.997|2|0|1|1|
|L permutation|Gold100|.884|1.000|1.000|4|0|0|1|
|L permutation|fresh128|.928|.990|1.000|1|0|0|0|
|T permutation|Gold100|.922|.999|1.000|2|0|0|1|
|T permutation|fresh128|.916|1.000|1.000|2|0|0|1|
|ALL permutation mix|Gold100|.923|.999|1.000|2|0|0|1|
|ALL permutation mix|fresh128|.934|.994|1.000|2|0|0|0|
|ALL permutation informed|Gold100|.905|.980|1.000|6|0|2|5|
|ALL permutation informed|fresh128|.904|.969|1.000|6|0|4|5|

The deficit transfers, but mostly **prefix-only**, and much rarer in the topology-specific releases. The best nonprefix fresh example is packed GL5 root 22229112, informed exact-identity native model, exact length 7. q0=6.92e-17, q1=1.66e-7, adaptive q2=.9996169, prefix q2=1.66e-7, T4 q0=7.69e-5. Witness:
1. force 1→3 (p=1.14e-10)
2. native 4→0 (p=.9996169)
3. force 3→4 (p=1.66e-7)
4. native 0→3 (p≈1)
5. native 2→0 (p≈1)
6. native 0→1 (p=.582216)
7. native 3→2 (p≈1)

The branch after native step 2 contains a second low-prior barrier. This is stronger evidence of conditional access than simple first-action failure, but q2 remains an oracle quantity; no proof orientation baseline cannot remove it.

## 2. Independent published PPO solver (CNOTRL)

Author model ZIP SHA256 `78405c516242675c87932fbeb4340dc72bf917916875d723bdb968c4f925ef4f`. The native policy receives raw matrix padded to eight qubits and returns 56 CNOT actions; source notebook uses 100 stochastic trajectories, 64-action cap. The frozen network reconstructed from weights is two tanh64 layers and output head; actual archive source never executed. Every possible embedded GL3 matrix (168) has a path <=6 using its three active wires. Bidirectional radius3 in native full8 graph finds exact shortest routes including any that use ancillary wires; in fact the complete shortest union has only 168 states. This is an exact audit in native action space, not an optimum claim about arbitrary GL8.

|Evaluation|n|q0|q1|q2|Rare2|Rare2+q1<.9|Rare2+prefix q2<.9|
|---|---:|---:|---:|---:|---:|---:|---:|
|Complete embedded GL3, full8 exact|168|.6035|.9318|1.000|57|13|0|
|Embedded GL5 (restricted GL5-subspace paths)|228|.0295|.2422|.5153|102|61|38|

For the latter row, only d inside GL5 is certified, no global GL8 optimum claim. The original full56 prior mass is applied to active actions; conditioning on active gates changes q0 only from .029523 to .029531, showing the failure is not merely probability assigned to ancillary actions. T4 q0=.033625. For GL3 full8 T4 q0=.5672, uniform q0=.00665. Native unmodified solver's best100 has 168/168 solved but 111/168 exact, mean excess .3988. Greedy 96/168 exact, all solved. Expected best100 exact from q0≈110.878. Native 100-run records are in cnotrl_rollouts.json.

**Severe raw witness.** Packed8 9241421688590370563, globally optimal 3 gates. Native q0=8.5657e-119 (ideal float64 softmax, some individual float32 gate probabilities can underflow); q1=2.0764e-47, q2=1, T4 q0=3.0406e-30. Force 2→1 (p=2.0764e-47), force 1→0 (p=4.1252e-72), native 0→2 (p≈1). Native greedy and every one of 100 stochastic rollouts instead use best 5 gates: 0→1, 0→2, 2→1, 1→2, 1→0. This is not a correctness failure; it is an optimality access failure. Independent solver family confirms it even when learned policy has no Gumbel tree search.

## 3. Critical ordinary rival: algebraic orientation

Motivated by root's independent AlphaCNOT symmetry finding, use native unchanged PPO in each of 24 algebraically equivalent presentations (6 active label permutations, 4 inverse/transpose variants), one greedy or stochastic trajectory/frame. No oracle; transform each successful sequence back with label conjugation, sequence reversal for inverse/transpose parity, and gate-direction flip for transpose. All successful circuits individually checked on all 256 inputs and none shorter than globally certified optimum.

|Method|Exact GL3 roots (of 168)|Solved|Mean best excess|
|---|---:|---:|---:|
|Native greedy|96|168|.5476|
|Native stochastic, best24|110|168|.4167|
|Native stochastic, best100|111|168|.3988|
|24 algebraic frames, greedy|168|168|0|
|24 algebraic frames, stochastic|168|168|0|

The extreme q0~1e-118 root is rescued by frame permutation (2,0,1), no inverse/transpose, with the exact three-gate route listed above; 4/24 greedy frames optimal. Thus not a claim that RL needs our intervention. The same trained model contains effective computation but the input frame obstructs it. **Ordinary orientation completely explains this particular tiny-domain phenomenon.** In larger GL5 embedded PPO, prefix/adaptive diagnostic survives, but native full8 optimum not known and symmetry has not yet been evaluated there. Do not combine the two findings as if same evidence level.

## 4. Primary literature culling

- [AlphaCNOT](https://arxiv.org/abs/2604.13812) and the authors' recent [AI-Assisted Discovery of CNOT Decompositions for Quantum Permutations on Constrained Topologies](https://arxiv.org/abs/2610.37045) already investigate reusable nontrivial CNOT identities and intermediate CNOT fusion. Their constructive remote-transposition family improves SWAP-based constructions. Do not claim novelty for learned circuit patterns, extra degrees of freedom from intermediate non-permutation states, or reusable identities themselves.
- [CNOT Minimal Circuit Synthesis](https://arxiv.org/abs/2510.23304) and [released model/code](https://github.com/RiccardoRomanello/CNOTRL): independent PPO model, actually applied above. Strong target for demonstrating exact frozen optimality access deficits; ordinary algebraic orientation falsifies a stronger need-for-new-training interpretation on GL3.
- [Equivariant Reinforcement Learning for Clifford Quantum Circuit Synthesis](https://arxiv.org/abs/2605.10910), NeurIPS 2026 camera-ready: directly undermines any claim that qubit relabeling as induction bias or random-walk curricula are original. Their size-agnostic equivariant model reports 99.2% exact 6-qubit two-qubit-gate optimization within seconds and generalizes to 30 qubits. This is the strongest future comparison; inverse/transpose invariance remains to inspect. Do not assume public weights or directly transferable action cost.
- [Policy Improvement by Planning with Gumbel](https://openreview.net/pdf?id=bERaNdoegnO): explicitly addresses root action omission by sampling without replacement and completed values; no guarantee for arbitrarily tiny-prior sequences with approximate values. Generic root coverage, random sampling and temperature are established techniques, not novel interventions.
- [Retrieval-Guided Reinforcement Learning for Boolean Circuit Minimization, ABC-RL](https://arxiv.org/abs/2401.12205): explicitly shows learned priors can harm novel design search and adjusts strength by retrieval. Novel-prior failure and weakening priors are therefore not original principles. A small exact horizon over AIG rewrite recipes could test this conditional access phenomenon, but objective/transition graph must be audited.
- [AlphaClifford](https://arxiv.org/abs/2608.18946): H/S/CNOT symplectic MCTS, useful extension to richer noncommuting action structures. No public checkpoint verified here; no actual audit claimed.
- [Pauli Network Circuit Synthesis with RL](https://arxiv.org/abs/2503.14448): realistic optimization with arbitrary Pauli rotations and Clifford blocks; [Qiskit gym](https://github.com/AI4quantum/qiskit-gym) supports related experiments, but no exact released model audited here. Requires different oracle.
- [Topology-aware circuit synthesis RL author repository](https://github.com/Quasar-UniNA/Topology_Aware_Quantum_Circuit_Synthesis_with_RL) contains 3q/5q model ZIPs; exact objective includes Clifford depth/CX depth, not this exact gate-count comparison. Candidate when stronger tests justified.

## 5. What survives

Retain the **scientific measurement** (exact q_k, late vs prefix separation, scalar-verified paths) and raw rare-action observation across policies. Do not assert no precedent anywhere for oracle repair curves, nor present an oracle as usable algorithm. Most rare2 cases are prefix-rescuable, so generic enhanced coverage is a serious rival. A robust claim of fundamentally novel training would need a phenomenon persisting through ordinary algebraic orientation, search budgets and known symmetry-aware policies. This phase rules out the easy path to such a claim rather than merely increasing seed counts. No more compute on tiny GL3 until a new discriminating hypothesis exists.

### Released equivariant model located

The paper's [code/data release](https://github.com/y-richie-y/cliffords-data) contains three public policy checkpoints and exact reference counts for 1,003 six-qubit Clifford circuits. Their README reports greedy 507/1003 exact, short gap-1 610/1003, heavy search 995/1003. These are upstream reported, not independently rerun. It offers genuine future leverage: compare input inverse/transpose after qubit relabel equivariance has been architecturally eliminated, but the model's objective counts two-qubit gates and permits local Clifford equivalences, so simple row-XOR replay and exact GL distances are invalid. Do not run arbitrary external evaluator scripts without independently establishing the model implementation and weighted verifier. No further experiment claimed in this tranche.

### Follow-up source check: inverse already used, do not rerun

The actual release was cloned for static inspection, revision `e396e233d1d877965b9de3cce8e6e770e8843669`. Safe `torch.load(weights_only=True,map_location='cpu')` succeeded on the 6FC state dictionary; no upstream code executed. The release's `scripts/run_paper_1003_modes.py` explicitly defines greedy as direct/inverse best-of-two and only reports recorded paper-scale results. More decisively, Appendix E of the [paper's full text](https://arxiv.org/html/2605.10910v2) credits the inverse-tableau trick to Gidney; all published major searches employ both target and inverse, with 512-step caps, and 4 temperature schedules. The last exact-recovery milestone consumed 29,143,574 complete reductions. **Inverse duality is established prior art in this exact setting**, so our proposed redundant inverse test was cut before running.

An independently runnable future experiment, if a new hypothesis justifies it: original target M is a binary symplectic matrix (phase-free; signs can be corrected for zero CZ cost). Native generators H, S, CZ are involutions in that representation. Their right multiplication updates columns; verify each generator by direct Pauli conjugation and replay product mod 2. The public model uses `CliffordBlockEquivariantMPPolicy` in `local-evaluator/zxai/models/policies.py`, not its simple variants. Legacy block-encoder weights need a deterministic 32-state feature table (four bits, rank1/rank2, diagonal flag, offdiagonal flag), layer norm and two GELU linear layers; CZ head legacy edge-flag coefficient folds into its bias if present. Reproduce the two message passes with 128-dimensional features, nine progress features, local and global pooled statistics, and H then S then lexicographic CZ action order. A model-free matrix replay should compare the original target and each back-transformed solution, and reject any allegedly successful sequence whose matrix product differs. The supplied NPZ has `targets[1003,12,12]`, `names[1003]`, `true_optimal_costs[1003]`; use allow_pickle=False and compare exact counts. SHA256: 6FC weights `fe82a8b9375d142dfb6cf43ad21e4979a32e033dec016419add38e2a5d1cd960`; targets `116997aaef7541b45515fdc97c6ef3d343c49894e5042a14303941c3a11f19d6`; counts CSV `3872f9ffcea1d5ba134ffd79a55a430f889185ba7cf725d3187cf951f2aaf6e9`.

The distinct candidate is free-local-gate framing rather than inverse or relabel: independently draw local Clifford products L/R (generated by H and S on each qubit) and decode LMR; apply known zero-CZ inverse local contexts to recover M exactly. This preserves minimum CZ cost by conjugating/composing with zero-CZ gates, but changes the local-step contribution to training cost, so compare reported CZ counts, separately tracking all gates and forward calls. Alternatively transpose is expressible as H-on-all-wires conjugation of inverse because Mᵀ=Ω M⁻¹ Ω, so not categorically independent of the local frame idea. Compare against matched-call direct/inverse stochastic T4 and ordinary greedy; preregister fixed target subset and local frame RNG, avoid adaptive test tuning. This is an unrun proposal, not established novelty; need specific literature culling around local Clifford double cosets and exact synthesis before investing. No further compute in this phase.

## 6. Free-local framing actually tested on the equivariant Clifford model

This was subsequently authorized as a separate outcome-driven external question. The released policy does not quotient out independent local H/S bases: the raw four bits of each 2×2 block enter the learned encoder (alongside rank and diagonal/offdiagonal flags), and the progress features distinguish diagonal identity. Simultaneous qubit relabeling is architecturally equivariant; different local bases are visible. Frozen CPU-only experiment follows PLAN.md. No arbitrary upstream execution. Independent functional 6FC forward reconstructed from strict weights-only tensors; action order H, S, lexicographic CZ; legacy 32-state embedding evaluated from the raw checkpoint. Fixed relabel-logit test max absolute error 3.8e-5. All reported successful direct, inverse and free-local decoded circuits independently replayed via exact symplectic matrix product, no alleged optimum below supplied reference. The phase-free generator set consists of involutions; inverse decoding reverses action sequence. For original M and free local L/R, solve LMRE=I and then original M R E L=I. Context counted in total original actions, but contributes zero CZ. These transformations preserve certified two-qubit optimum. No claim for full signed Clifford count.

Preselected uniform 64/1003 targets, seed 178438, 512 generator applications per trial (plain greedy and native stochastic, no no-loop scan as Appendix E specifies that safeguard for larger-qubit sweeps). The paper's full greedy 507/1003 is an upstream recorded result and not exactly reproduced here; selected sample's direct/inverse 20/64 result is substantially lower proportion. We do not infer discrepancy cause; this is independent frozen reconstruction rather than claim of reference reproduction. Both base and altered methods use the exact same reconstructed network.

| Search, including same 2 greedy direct/inverse baseline | Exact CZ optimum | Successful targets | Forward calls | Mean excess CZ among solved |
|---|---:|---:|---:|---:|
|Direct/inverse greedy only|20/64|58|20,456|1.3793|
|+6 free local frame greedy|34/64|63|71,881|.6190|
|+6 direct/inverse T4 samples|24/64|64|38,581|1.2969|
|+direct/inverse T4, matched call budget|28/64|64|71,881|1.03125|
|+direct/inverse T1, matched call budget|35/64|64|71,881|.59375|

The first two augmented comparisons match trial counts; greedy looping makes them **not compute-matched**. The registered follow-up matches 51,425 extra network calls, counting truncated attempts and preserving original shared baseline. T4 includes original six arms; T1 has 19 completed arms plus partial final arm, T4 17 plus partial; neither final partial arm produced a solution. **Local framing does not outperform an ordinary T1 stochastic control.** Do not present the apparently positive equal-trial result without both cost-matched controls.

Nevertheless, the recovered optima differ. 7 targets optimal only under local framing vs T1, 8 only T1, 6 optimal under local frames but missed by both T1 and T4. Union of all three augmented methods 43/64, but it consumed their combined budget, not a fair performance claim. Specific witness: target circuit_83_14 has true optimum 14 CZ, best direct/inverse greedy 19 CZ, both compute-matched stochastic settings best 16 CZ, and **two independent local frames** each give certified 14 CZ: first frame 40 model calls + 19 local context gates; second frame 37 model calls + 27 local context gates. Both full gate sequences and exact transformed contexts archived. This represents policy sensitivity beyond its built-in relabel equivariance and published inverse trick; it is not a generally better algorithm. Other local-only examples: circuit_53_13, circuit_41_14, circuit_27_9, circuit_64_9, circuit_8_6.

Decision: **cut simple greedy local framing as superior standalone method**. Retain empirical complementarity and specific raw paths; a new hypothesis must justify any further mixed framing/search method. No claim of novelty for free local Clifford equivalence (a standard synthesis construction). Files eqcliff.py, eqcliff_budget.py, eqcliff.json and eqcliff_budget.json record every action and full context for all attempts. Reproduction requires Python torch2.15 and NumPy, public clone /tmp/eqcliff-research at specified revision, no upstream import; run eqcliff.py then eqcliff_budget.py. Total elapsed local CPU approximately 17 seconds for first audit and 15 seconds for budget control. No GPU or training.
