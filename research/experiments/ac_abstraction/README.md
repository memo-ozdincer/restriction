# Andrews–Curtis primitive composition: discovery pilot

Plans [initial](PLAN.md) and [conditional follow-up](PLAN_BALANCED.md)
registered before training, source snapshots hashed and verified on Trillium.
This original finite-graph experiment is not a reproduction of ACSolverX,
does not solve an open conjecture, and uses a small 16,744-parameter
MLP rather than an LLM. All arms share full parameter count, but inactive
program heads are unused in primitive/static arms. Goal: any ordered pair
of distinct signed generators; exact free-group elementary moves (four
right multiplications ± and eight signed single-letter conjugations).
All length-cap violations consume a primitive slot and leave state unchanged.
Horizon 16 and cap 10, 169,992 states reachable from goal under cap;
BFS exact shortest distances used *only* to stratify roots and audit effects.
No witness/solver score enters training or policy features. Symmetry orbit
hash split of root states; trajectories can naturally encounter heldout
states as intermediates, so report never-visited subset in training records.
This is not an equivalence-class/provenance split of genuinely distinct
mathematical problems: all states are AC-trivial by construction.

## Initial experiment (job 2963438)

All arms 1,800 updates ×128 episodes ×16 padded primitive slots per seed,
four paired seeds (42–45). Common ordinary prefix 400 updates; all four
fork hashes match by seed. In macro arms half training episodes primitive
only. Other episodes freely select one of 12 elementary actions or 12
macro options (four each of lengths 2–4). Random and frequency static
programs fixed at fork; frequency uses only successful common-prefix
training traces. Endogenous selects option and emits all context-dependent
tokens before executing, via shared primitive logits, learned option/slot
parameters and previous-token biases. Only binary terminal reward and
batch-centered REINFORCE with Adam. Every accepted episode independently
replayed using a separate list-reduction implementation.

All 16 training runs completed, exit 0, Trillium node tri0187, 192 CPUs
allocated/16 actual workers, 20 seconds, 26-second queue. Initial debug
request rejected because unrelated job active; compute override submitted
once, same def-zhijing account. See [submission attempts](submission_attempts.txt),
[source checksums](source.sha256), [scheduler evidence](scheduler_evidence.txt),
and [results](results/). All retrieved data hashes verified. No further
seeds just to polish. Each run has complete parameter arrays, checkpoints
of metrics, resolved configuration and primitive counters; final fresh
independent replay/diagnostics in [audit.json](audit.json).

| Mode | Train hits (921,600) | Active primitive slots | Heldout primitive-only (4096) | Macro-on (4096) | Hard d7–9 primitive-only (1536) |
|---|---:|---:|---:|---:|---:|
| Ordinary | 489,198 | 10,186,253 | 2,146 | 2,146 | 304 |
| Random chunks | 485,553 | 10,217,338 | 2,042 | 2,072 | 238 |
| Frequency chunks | 495,344 | 10,154,967 | 2,228 | 2,227 | 306 |
| Endogenous programs | 483,899 | 10,222,041 | 2,092 | 2,109 | 271 |

Padded slots common: 14,745,600 each arm. All four arms 7,098
mixed-success updates (out of 7,200); fork common solve 934/4096.
No compelling improvement from autonomous programs. Frequency slightly
higher than ordinary overall, almost identical hard solves; four seeds
insufficient to claim generic superiority. Each run evaluates eight strata,
128 draws per stratum (2–9), fixed seed/checkpoint; independent fresh
evaluation also uses new draws/randomness.

| Mode | Fresh primitive-only (4096) | Fresh macro-on | Fresh hard primitive-only |
|---|---:|---:|---:|
| Ordinary | 2,157 | 2,157 | 286 |
| Random | 2,086 | 2,110 | 258 |
| Frequency | 2,268 | 2,251 | 309 |
| Endogenous | 2,136 | 2,111 | 265 |

Heldout root subset not observed even as intermediate during training:
ordinary 350/1131, random 325/1132, frequency 358/1136, endogenous
352/1150 (different visited subsets across arms, not paired). Heldout
roots are not globally novel if reached during training; independent
fresh replay does not claim unseen-intermediate status.

### Why a follow-up is informative rather than replication

The policy almost completely stopped selecting chunks. Endogenous
4,690–8,168 selected chunks per seed over 1.82–1.87M active post-fork
primitive actions. Since extra executed macro tokens at most planned
tokens minus number of invocations, the fraction of *all* post-fork
decision points that selected a chunk is bounded above by 0.26–0.45%.
Eligible optional-episode denominator not recorded in run 1, so no
exact rate for eligible choices. Final conditional gate mass averaged
0.026–0.179% across seeds on depth4–9, even though 12/24 nominal choices
are macros. Nominal untrained choice probability ~50% subject to horizon.
Fresh logs give 345–447 distinct programs per endogenous arm over 2,048
forced conditional chunk choices on independently sampled depth4–9 roots.

Forced conditional choice diagnostic, not policy-level performance:
apply the learned program, length-matched random primitives, or same
trained primitive policy with stepwise state feedback to same root.
Exact BFS distance reduction after 2–4 moves measured post hoc.

| Trained arm | Selected program distance reduction | Random distance reduction | Feedback primitive distance reduction |
|---|---:|---:|---:|
| Random chunks | +0.014 | +0.017 | +0.616 |
| Frequency chunks | +0.024 | +0.017 | +0.696 |
| Endogenous | +0.115 | +0.015 | +0.620 |

Endogenous composition improves over random equal-length open-loop
programs but is clearly weaker than reactive primitives. Across the
8,192 independent conditional program probes per arm, zero terminal
wins for the macro program (roots specifically depth4–9), compared
to ordinary stepwise feedback winning 52 (random/endogenous arms) or
112 (frequency). Independent list replay verifies every chosen program
result, not just successful outputs. This is evidence of learned
bias of a program generator, not discovery of meaningful mathematical
abstractions. The low gate usage means opportunity starvation is plausible;
follow-up externally allocates some compound decisions without reward
changes, rather than simply scaling the initial weak mechanism.

## Follow-up (job 2963454): give arbitrary programs a real training opportunity

The registered [follow-up](PLAN_BALANCED.md) masks policy groups based
on an independent 25% macro allocation at eligible decision boundaries in
the optional half of training episodes. The policy learns conditional
choice within its allocated group, and, for endogenous, every generated
primitive token. The group allocation receives no policy-gradient credit.
This prevents the original gate from starving program learning. A group
not fitting remaining budget cannot be allocated. Same common prefix,
exact reward, roots, padded primitive slots, shared primitive decoder,
model, seed, and number of updates. Ordinary records reused only after
verifying identical common fork hashes. Compare allocation-on evaluation
with all episodes eligible as an assisted configuration; free-choice
relative group logits were not trained and are diagnostic only.

All 12 follow-up jobs completed 2963454 on tri1119, 192 CPUs/12 workers,
21 seconds, 13-second queue, account def-zhijing compute, exit 0.
See [initial and follow-up submission records](submission_attempts.txt),
[balanced snapshot](source_balanced.sha256),
[balanced scheduler evidence](scheduler_evidence_balanced.txt),
[balanced results](balanced_results/) and [fresh audit](audit_balanced.json).
All retrieved outputs match remote hashes. Five unit tests total
(including allocation test verifies masked group score sums vanish and
external selection independent of suppressed macro logits).
Every accepted training and evaluation episode independently replayed.

| Mode | Train hits | Active primitive slots | Heldout primitive-only (4096) | Free-choice macro-on | Allocated macro-on | Hard primitive-only (1536) |
|---|---:|---:|---:|---:|---:|---:|
| Reused ordinary | 489,198 | 10,186,253 | 2,146 | 2,146 | 2,146 | 304 |
| Allocated random | 421,376 | 10,887,491 | 1,995 | 931 | 1,501 | 226 |
| Allocated frequency | 392,031 | 11,114,815 | 1,953 | 1,415 | 1,225 | 214 |
| Allocated endogenous | 444,060 | 10,627,516 | 1,989 | 1,728 | 1,704 | 210 |

| Mode | Fresh primitive-only | Fresh free-choice macro-on | Fresh allocated macro-on | Fresh hard primitive-only |
|---|---:|---:|---:|---:|
| Reused ordinary | 2,157 | 2,157 | 2,157 | 286 |
| Allocated random | 2,008 | 912 | 1,544 | 222 |
| Allocated frequency | 1,952 | 1,433 | 1,268 | 228 |
| Allocated endogenous | 2,022 | 1,790 | 1,716 | 234 |

| Mode | Total eligible decisions | Allocated macro decisions | Executed macro tokens |
|---|---:|---:|---:|
| Random | 3,231,805 | 808,201 | 1,780,558 |
| Frequency | 3,130,583 | 783,145 | 2,053,421 |
| Endogenous | 3,130,684 | 782,628 | 1,598,984 |

Nominal 25% allocation respected in each arm (~25.0%). The learned
policy prefers shorter programs, so actual average macro lengths differ
despite equal offered lengths and allocated probability. All arms
14,745,600 padded primitive slots. Actual active actions differ,
partly because earlier successes stop trajectories; balanced variants
consume more active actions than the ordinary arm and still lose in
primitive-only evaluation. Model-call counts are not equal (open-loop
program token logits reuse state computation); no claim of perfect
compute parity. Explicit decisions and program token counts recorded.

| Trained allocated mode | Selected program distance reduction | Random equal-length reduction | Feedback primitive reduction |
|---|---:|---:|---:|
| Random | +0.101 | +0.008 | +0.482 |
| Frequency | +0.092 | +0.010 | +0.525 |
| Endogenous | +0.202 | +0.009 | +0.463 |

Autonomous program composition clearly learns better local open-loop
behavior than fixed alternatives under real allocated training. The
trained allocator-on policy also outperforms either static program
variant across all four paired seeds. But all three allocated arms
remain worse than ordinary on heldout unassisted solves, and the
same arm's primitive-feedback decoder still makes substantially more exact distance
progress than these learned context-conditioned programs. This rejects
the simple explanation that the initial null effect was due only to
starved macro usage. It does not rule out more expressive mathematical
abstractions such as parameterized symbolic procedures; our grammar
is only 2–4 primitive tokens emitted from one observed context, rather
than a full programming language. No evidence of durable strategy-level
transfer, no reason to repeat this exact contrast or scale it for polish.

## Reproduction and location

Run from this directory with NumPy:

    OPENBLAS_NUM_THREADS=1 python3 -m unittest test_environment test_balanced -v
    OPENBLAS_NUM_THREADS=1 python3 train.py --workers 4 --steps 1800 --out new_results
    OPENBLAS_NUM_THREADS=1 python3 train_balanced.py --workers 4 --steps 1800 --modes random frequency endogenous --out new_balanced
    OPENBLAS_NUM_THREADS=1 python3 audit_results.py new_results --out new_audit.json
    OPENBLAS_NUM_THREADS=1 python3 audit_results.py new_balanced --balanced --out new_balanced_audit.json

Remote original runs kept at
/scratch/memoozd/rrl/ac-abstraction-20261128-a and
/scratch/memoozd/rrl/ac-abstraction-balanced-20261128-a.
Source snapshots remain byte-exact (source.sha256, source_balanced.sha256);
source_dirty text documents repository state at staging, and externally
specified SOURCE_COMMIT exported during submission. Final weights are
compact JSON, all tracked experiment artifacts are small enough to archive.
Fresh re-evaluation uses saved weights, new deterministic seeds and raw
native independently checked paths; floating point evaluation samples need
not exactly reproduce remote trajectory draws on other architectures.
