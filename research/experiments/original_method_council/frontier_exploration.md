# Frontier exploration council: discovery is not access

2026-12-02. New experiment proposals begin from our own archived phenomena. Literature is consulted afterward as a veto on methodological novelty. User clarification prioritizes hypothesis-driven experiments and raw results even when a mechanism is not yet known. No new training or GPU jobs. Two registered small CPU diagnostics actually executed: [plan](frontier_access/PLAN.md), [AC exact script](frontier_access/run.py), [AC outputs](frontier_access/results.json), [latent script](frontier_access/latent.py), [latent outputs](frontier_access/latent_results.json), [all latent predictions](frontier_access/latent_raw.json.gz).

## 1. Raw observations which drive the question

- AC root41245, mature adaptive policy avoids one action at `(y,YX)` with probability only `3.616e-8`, although the successor solves with probability `.99998`. This was a late state witness; the original root is five steps away. Can the root failure be repaired by unlocking just one choice, or are multiple low-probability choices compatible only together?
- Pinball gen150/gen200 both fail one actual physical trajectory, while handoff at frame160 solves, but 12 native resamples beat 12 handoff candidates. Do not train handoff as though every discovered complement is a useful method.
- Lean factorial witness: A picks the right witness but can't execute, B picks the wrong witness and performs useful arithmetic. Their cross succeeds without edits, but blind crossing on genuinely unsolved roots is 0/6. RRL learns a different signature, not necessarily a different skill. These demonstrate that a successful local act and the decision activating it are scientifically separate; not that any failure can be rescued.
- The NAND short-circuit and min/RPS raw studies show that apparently correct values are not interchangeable representations; the pointer example even gives a correct terminal computation after an apparently wrong intermediate decoder. Thus the analogue of an AC “entrance” is not necessarily a meaningful symbol in latent computation.

## 2. Executed: exact oracle deviation budget measures the access gap

This is an oracle **diagnostic upper potential**, not a deployable search policy, not a trainer. Let V(k,h,s) be optimal frozen-policy success when an oracle may select at most k legal single actions within h moves, whereas all other actions are sampled from original policy. Terminal remains identical; no extra moves. At each state use max of deferring the deviation (ordinary policy expectation) and spending one on the best legal action. Exact graph hash and checkpoint weights; all 24 released roots of historical seed43. Native h64. Registered before execution. 12.66s local CPU on second run (first deterministic run 12.76s), exact graph 350356 states. Later path recovery triggered by first result, not replication for significance.

| Checkpoint | Median native q | Median one deviation | Median two deviations | Median choose optimal first move only | Median pass128 native |
|---|---:|---:|---:|---:|---:|
| Common | .0001910 | .019256 | .681564 | .004664 | .024148 |
| Ordinary final | .00004432 | .055558 | .907138 | .002873 | .005658 |
| Adaptive final | .984809 | .999543 | .999989 | .989300 | 1 |

There is **no** distance>2 root with q<.001 and one-deviation>.9; the interesting gap is often a two-coordinate decision. Exact witness root41245:

| Arm | Native | One deviation | Two deviations |
|---|---:|---:|---:|
| Common | 3.482e-5 | .009250 | .956396 |
| Ordinary | 1.583e-7 | .004830 | .999413 |
| Adaptive | 3.130e-5 | .050852 | .944585 |

The ordinary final model's conditional competence is almost perfect, yet native success fell hundreds of times. The oracle with two substitutions follows this actual five-step greedy trace, and succeeds:

**Root 41245**, exact greedy path (all controls other than the two marked `forced` are native greedy, not the stochastic policy used in DP):

| State | Action | Forced? | Native p | Native q after action |
|---|---:|---|---:|---:|
| `('xxyXX', 'YXY')` | 5 | False | 0.998101 | 6.75636e-10 |
| `('xyX', 'YXY')` | 5 | False | 0.999914 | 5.39581e-10 |
| `('y', 'YXY')` | 2 | True | 0.000209809 | 1.38256e-06 |
| `('y', 'YX')` | 0 | True | 3.12318e-07 | 0.999515 |
| `('X', 'YX')` | 3 | False | 0.843683 | 1 |

**Root 332592**, exact greedy path (all controls other than the two marked `forced` are native greedy, not the stochastic policy used in DP):

| State | Action | Forced? | Native p | Native q after action |
|---|---:|---|---:|---:|
| `('XXyxy', 'xyXYY')` | 9 | False | 0.774597 | 2.93058e-06 |
| `('XXyxy', 'yXYYx')` | 11 | False | 0.999953 | 2.93062e-06 |
| `('XXyxy', 'XYYxy')` | 1 | False | 0.79696 | 3.4405e-06 |
| `('XXyyyx', 'XYYxy')` | 8 | False | 0.902382 | 3.53507e-06 |
| `('XXyyyx', 'YYxyX')` | 4 | False | 0.999599 | 2.18056e-06 |
| `('Xyyy', 'YYxyX')` | 4 | False | 0.85446 | 1.75556e-06 |
| `('yyyX', 'YYxyX')` | 3 | True | 3.1325e-05 | 1.29249e-06 |
| `('yyyX', 'YYxYY')` | 7 | False | 0.544251 | 1.14917e-06 |
| `('yyXy', 'YYxYY')` | 2 | True | 5.30972e-08 | 0.964768 |
| `('yyXy', 'Y')` | 7 | False | 0.964357 | 0.999514 |
| `('yXyy', 'Y')` | 7 | False | 0.970241 | 0.9999 |
| `('Xyyy', 'Y')` | 0 | False | 0.99794 | 0.999946 |
| `('Xyy', 'Y')` | 0 | False | 0.99751 | 0.999987 |
| `('Xy', 'Y')` | 0 | False | 0.999818 | 1 |

Root332592 shortest distance11; common two-deviation q .1040, ordinary .8169, native q only order 1e-6 in both. Both forced choices on ordinary greedy route extremely rare (3.132e-5 and 5.31e-8). This is not random sampling uncovering a complete lucky native trajectory. However exact oracle knows the native graph; success is not evidence that the learner has already inferred either forced action, nor is the oracle one/two-deviation success directly compute-comparable to native pass128. It is evidence that very few actions can expose a long chain of useful otherwise-native computation. This result is one historical seed/root bank; no population claim, and adaptive already solves most roots natively. Do not train on these held-out roots or on their oracle actions.

**Research question:** where did the ability to take action get lost, despite learning the ability to exploit it afterward? Is it single-choice starvation, or coordinated discovery starvation? We should give learners fresh decision freedom, not tell them those two moves. Generalize to latent recurrence rather than scaling AC benchmark.

## 3. Executed: direct latent analogue with the same computation budget

Existing block-handoff experiment changed the entire remaining schedule. New question: can *exactly two individual block substitutions*, separated in time, unlock a path that every possible one substitution fails on, with original periodic schedule everywhere else? Frozen seed42 RL weakly soft-tied four-block pointer model. Same encoder, rows, readout, no retraining. First 64 historical native and OOD instances, fixed number of calls h4 and h15 respectively. Enumerate each one- and two-position substitution. Random full schedules as equal-candidate-count control; homogeneous repeated fixed blocks as another control. Oracle union is only potential, not an available selection method. Input and all decoded trajectories saved. CPU 6.10s. First attempt completed calculations but failed serializing numpy integer random schedules; cast to Python ints, rerun unchanged schedule bank and counts.

| Bank | Native full path / final | One substitution oracle union | Two substitution oracle union | Homogeneous (4 candidates) union | Random equal count union |
|---|---:|---:|---:|---:|---:|
| Native 64 h4 | 61/61 |64/64 |64/64 |64/64 |64/64 |
| OOD64 h15 | 4/7 |23/41 |45/57 |17/21 |64/64 |

There are **10 OOD instances solved exactly at every step by two substitutions, despite ALL one-substitution schedules and homogeneous schedules failing the terminal task** (14 two-only terminal successes). Example OOD item1 (zero indexed):

```
truth     [5,0,6,4,3,1,8,12,13,15,14,2,11,7,10]
native    [5,0,6,4,3,1,8,12,13,12,13,15,15,11,11]
change3   [5,0,6,4,3,1,8,12,13,12,11,7,14,8,12]
change6   [5,0,6,4,3,1,8,12,13,15,14,2,11,11,11]
both      [5,0,6,4,3,1,8,12,13,15,14,2,11,7,10]
```

One-based call3 replaces block2 with 0, call6 replaces block1 with 0. Every decoded step is identical and correct through step9 for all four executions, yet the interaction of two early choices determines whether steps10-15 are legal. This is a raw witness of **hidden coordinated computational choice**. The same frozen weights can express the required complete 15-hop computation, but normal schedule cannot. Item2 substitutes calls2 and4, native first wrong at step6 and single-replacement traces fail at later points; full path likewise resolves.

Critical negatives: all native failures are already accessible with a single substitution and a homogeneous execution; no observed evidence for new native *reward* support requiring multiple changes. Equal-count random schedules (945) reach all OOD cases, better than pair-restricted enumeration. Best fixed random schedule gives 22/64 finals, 17/64 exact paths, best pair 18/64 finals,9/64 paths; no meaningful deployment claim. Most important unknown: can a model *learn* these hidden choices without external selection, on a nontrivial native task? Our test is one soft-tied policy, not a universal strictly tied recurrence result. Active choice scheduling is not new (see below); the coordinated latent choice effect is the hypothesis worth taking forward. Do not train on OOD examples.

## 4. Rank future experiments by frontier relevance, not novelty of equipment

### A. Minimal latent choice budget: discoverability vs coordination (highest)

From the two concrete witnesses above: perhaps latent computation has abundant executable skill but *the decisions governing use* interact across time and lack terminal gradient. Benchmark should avoid native saturation and inaccessible truth at all budgets. Use small compositional program execution (native random fresh instances with a mix of at least two opaque operators and a control requiring genuinely long dependent execution). Evaluate native and harder fresh samples with a shared frozen encoder/readout; compare fixed recurrence, one and two per-instance substitutions (oracle measurement only), random full schedules, homogeneous blocks. Raw exact pair where each substitution independently fails but both succeed; verify equal decoded prefix so the useful control signal precedes any visible failure. If many such failures on native task, a subsequent parameter-matched arm may learn internal choices with terminal RL (not claim novel routing, not supervise oracle choices). A multistep oracle improvement over same-budget random schedules is unnecessary for scientific evidence but necessary if we claim sparse search is advantageous. No GPU until CPU native reward support distinct from simple saturation is established.

### B. Equivalence stress test without any patching

The min/RPS example tells us that correct symbolic value is not a well-defined interface. Ask how far the latent representation is a partially contextual object even under fully natural inputs. Generate pairs of equivalent expression subprograms (exact same native value), then plug each into independently generated outer expressions; exact native terminal verifier only. Compare fresh matched-semantics, same-context outputs under complete *unmodified* computation. Cross contexts and compare expected differences, including contexts that purposely ignore left child due to short-circuit. Stratify by both standalone accurate vs not, and by each outer context's inherent native difficulty. Raw examples should be unpatched equal semantics, unlike normal activation patching. If discordance tracks irrelevant subprogram provenance when depth/token count/operators matched, shows latent interface mismatch in native inference, as opposed to out-of-distribution state replacement. Then use interventions as a diagnostic, not objective. This is an important generalization measurement, not a new training method. Negative: ordinary CE and reward-only models may improve equally with simple mixed-task distribution.

### C. Opportunity atlas across training: when is reachability sacrificed for competence?

Save early/middle frozen checkpoints from new small algorithm task; report exact per-native-instance time of executable capability vs time when native choice probability changes. Never label a specific action as desirable. For explicit state machine this is exact q and V(k,h,s); for latent model use fixed bounded schedule sensitivity or legal alternative internal work, with equal call budget. Track examples where both capability and access improve, where only one improves, where both decline. Distinguish ordinary from frozen zero-update controls. This directly extends RRL/RTU critique: concentration of a selected behavior is not necessarily capability attainment. Can motivate intervention targeted to a real failure mode rather than a fashionable regularizer.

### D. Native conditional computation in a strictly tied transformer (long-term fundamental)

NAND learned correct short-circuit before one operand resolved. Can a generic tied transformer discover *which information it does not need*, without manually exposing gates or supplying dependence labels? Train on shallow independently generated mixed operations with terminal rewards only. Test matched expression families where one side changes complexity but not decisive input. Fix native loop horizon in training, audit correctness at all times only afterward; evaluate with counterfactual values of irrelevant branch as real input, and measure time until output distinguishably correct under all relevant paired inputs. Include cases where both are necessary, and slow wrong or lucky-early guesses. No new synchronization, early-exit or stability loss; science of spontaneous mechanism, not design by human taste. If effect at tiny scale independent of local inductive bias, graduate to small text/algorithm recurrence before expensive pretrained LLM work.

## 5. Prior-art veto (searched after hypotheses)

- Layer-order choice is not an original method. [Instance-wise layer reordering (ICLR 2021)](https://openreview.net/references/pdf?id=bBtSYi2KPZ) explicitly learns per-input layer order. [Program-of-Layers](https://arxiv.org/abs/2606.06574) uses frozen transformer layer operations; do not present our alternate schedule controller as new. [Mixture-of-Depths](https://arxiv.org/abs/2404.02258) is conditional compute allocation. The raw two-only substitution witness, access-vs-competence comparison, and uncontrolled timing are the actual research question, not routing novelty.
- Optimal budgeted interventions are old: [Intervention Aware Shared Autonomy](https://all.cs.umass.edu/pubs/2021/Tan%20et%20al%20-%20Intervention%20Aware%20Shared%20Autonomy.pdf) studies limited corrective actions. Our exact DP serves as a capability diagnostic, not an algorithm claim. Allowing oracle help is NOT an acceptable training mechanism under the current philosophy.
- [Inducing Causal Structure for Interpretable Neural Networks](https://proceedings.mlr.press/v162/geiger22a.html) explicitly trains aligned interchange interventions. [Causal Abstraction](https://arxiv.org/abs/2301.04709) unifies state swapping, patching, etc. Thus don't force a human-defined equivalent-state target, don't call native-equivalence tests a wholly new method, and don't infer that stable semantic readouts are enough.
- [Out-of-distribution generalization via composition: A lens through induction heads in Transformers](https://doi.org/10.1073/PNAS.2417182122) has a common-bridge representation hypothesis for composition. Native contexts that work alone but not jointly must therefore go beyond the already-known need for compatible bridge representations. Our physical and latent raw witnesses motivate specifically coordinated hidden-control choices, not redescribe bridge learning.

**Recommendation:** pursue a fresh native non-saturated minimal latent task and exact sparse-control audit before choosing trainer. Current strongest raw data say (i) single symbolic actions can expose long competent suffix; multiple rare entrances may be needed, (ii) even complete latent traces up to nine steps can conceal coordinated decisions that affect much later correctness. Both phenomena need a learning intervention that obtains access to computational freedoms without specifying meaningful choices. New mechanism not yet established, and GPU allocation is premature. The user's revised standard allows such diagnostics as discoveries in their own right; no need to market a known scheduler as novel merely to answer that question.

## 6. Adversarial review of root's computation-age result (new frontier experiment proposal)

Root's matched-cycle refinement is particularly strong: after restricting to original correct full path and *all* delay arms perfectly decoded, deduplicating shared checkpoint initialization, n=8, 1558 common cases, correct suffix under 1/2/4/8-state semantically returning delay = 5/694/1106/1142. Same elapsed eight calls, same semantically correct seam at restoration, same exact future table and goal. Unlike simple longer-depth accuracy, failure is exposed *after* an entirely correct completed detour; even the correct native future cannot consume the returned latent representation. This is not evidence that symbolic age alone caused it.

### Strong alternative explanations (do not suppress)

1. **Fixed-point absorption.** A repeated key under a static self-loop table can induce a correctly decodable latent attractor whose internal coordinates no longer support a transition upon table restoration. Rotation periodically forces state change and can avoid absorption. This explanation predicts the largest discontinuity between cycle length1 and all lengths>1; the reported graded increases for 2→4→8 suggest an additional effect but do not identify it. Random native permutation tables contain self-loops, but eight consecutive repeats exceed the native max horizon4, so don't claim self-loops are categorically out of distribution or that training saw eight idle steps. Measure latent distance/derivative/singular behavior only afterward; small changes may coexist with useful computation, recurrent orbit is not automatically better.
2. **Context-edit selection.** Each truncated cycle swaps two legal successor records but not the same two records, and the full-length arm is unedited. The shortened cycle lengths produce different keys near the edited edge, differing attention distributions and exposure to specific rows. Equal edit *counts* and unchanged future do not equalize these differences. The transition back to original rows might be a one-time OOD shock, not an effect of computational history at all. A dummy swap on unvisited entries when enough spare states exist would measure edit-shock directly; shuffle row presentation identically across all conditions, compare original/edited with same visited cycle and exact truth.
3. **Frequency/recency instead of occupied state count.** Eight delay calls revisit each key eight/four/two/one times in length1/2/4/8 conditions. Last pre-return predecessor differs; regularity, repetition, run length and the diversity of actual attention keys are confounded with distinct state count. Returned key is not a sufficient statistic for latent execution. This is the intriguing scientific result, not cause identified. Conditioning on perfect delay and base paths is the right within-case demonstration but can select easy states/checkpoints, so report unconditioned and matched scopes as descriptive, not a causal population estimate.
4. **Latent phase/implicit terminal halt.** Model can be trained to map query to an output state with low internal update, while continued forward calls are not meaningful native progress under a self-loop. This is a representation convention, not necessarily a computation-duration hazard. It may be appropriate if native task usually ends shortly; external table changes were not part of training. We should not fix this by rewarding generic drift resistance or canonical states, because historical RPS and NAND instances show that opaque variants can be computationally beneficial.

### Fresh universal diagnostic: semantics-preserving detours with no input-context mutation

The same model should receive fixed immutable randomly labeled successor/predecessor tables (+/− inverse permutations) and a native instruction tape. Each recurrence consumes exactly one opcode (either explicit streamed native opcode or a table row selected by the ordinary native instruction pointer; use matched variants). Train only on fresh random short tapes with terminal answer alone. Independent test set contains two identity detours with the same start and *exact same subsequent suffix*, matched physical length, counts of elementary operations, first/last two operations, and even counts of every opcode trigram. All detour steps are genuine changes of semantic state, not self-loops or injected mutation. Example 16-step pair (modulus > 7):

```
A: ++----++++----++   # visits 5 distinct values including starting value
B: ++++--++------++   # visits 7 distinct values including starting value
```

Both implement the exact identity, have eight plus/eight minus operations, start/end with `++`, equal all trigram counts (thus also matching bigram counts given boundary), physically 16 recurrent calls, return exactly the same value, and then execute the same suffix. Randomized label permutation, global sign flip, reversal, and independently matched detour pair draws reduce symbol-position quirks; use enough modulus to avoid wrap. Native operation tables never change. For models that directly receive entire tape the tape differs by necessity; also stream opcodes so suffix context is literally the same (only hidden state carries prior history). Do not give model intermediate values. A no-delay path is useful capability gate but not equal-compute method comparison. Compare terminal outcomes and actual all-hop traces on both unconditional test bank and jointly correct detour/baseline subset. Prespecify matching criteria and report if joint scope is too small. Add pairs matched occupied-state count but varying traversal ordering to show path diversity isn't the only causal variable. Controls for possible trivial strategy: arbitrary key permutations and suffix not identity, vary terminal key and verify complete paths; model could infer initial/current position directly from op counts, but it still must preserve the appropriate composition-relevant latent state when continued. Native training tasks should include noncommutative operators too to prevent learned shortcut count solve; a simple extension replaces ± with a matched multiset of generally noncommuting inverse pairs where both words evaluate to identity exactly, using known randomly generated finite permutation group action. No need for a new regularizer, scheduler, or reward shaping to test phenomenon.

**Primary discriminating result:** if matched low/high distinct-state detours have substantially different correctly decoded return-states' subsequent suffix performance under ordinary tied recurrence, context-edit and repeated-self-loop explanations are insufficient; the state transition trajectory itself carries causal information absent from the decoded state. If no difference, root result remains powerful *specific* dynamic-input fixed-point failure; reject general claim. If all arms fail delay or all suffixes succeed, task is saturated/uninformative, not proof of no history dependence. A frozen model trained on ordinary short tapes is enough; only consider GPU once tiny native recurrence obtains all-delay-correct examples, and the phenomenon exists under no input-edit controls.

### Novelty and frontier potential

Semantic-preserving transformation generalization itself is old ([Neural Program Analyzers under Semantic-Preserving Transformations](https://arxiv.org/abs/2004.07313), [Neural Program Models](https://arxiv.org/abs/2008.01566)). Longer-depth algorithmic generalization is also established ([Can You Learn an Algorithm?](https://proceedings.neurips.cc/paper_files/paper/2021/file/3501672ebc68a5524629080e3ef60aef-Paper.pdf)); [What Makes Recurrence Generalize Across Lengths?](https://borowiecki.dev/pdf/2611.29171) is especially close in using recurrent operators with atomic operation representations. None establishes methodological novelty for matched identity-detours, so don't claim it. The more specific frontier question from our own result is **whether the hidden computation's history of true semantic state transitions, rather than processor-call count, governs continuing a reasoning process after a completed and fully correct semantically null detour**. The matched tape design isolates this from simply making tasks longer or introducing stability loss. Rank high as an immediate diagnostic because the finding can survive or fail with simple cheap experiments. It is not yet a mechanism to improve a model; let raw trajectories decide whether a general mechanism is worth inventing.
