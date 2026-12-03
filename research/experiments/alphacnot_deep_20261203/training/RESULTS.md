# Training-objective audit and short Gumbel continuation: no distinctive learning signal

## Decisions and provenance

See preregistered PLAN.md. Public AlphaCNOT source revision d7107c5b3aee45b0d807260dca3f27dcb3b9a6a3, legacy fresh trainer, does not exactly reproduce the released 500,000-update protocols. Released mixed checksum and full config are in pilot_results.json. The legacy source distills Gumbel-MCTS action weights (KL) and max-Q (MSE), target refresh every 100 updates, B=64, 50 simulations, gamma=.99, +1 terminal identity, horizon100. Source informed reward is negative Hamming mismatch/n; mixed final reward is −1 per nonterminal action. Released informed protocol name indicates column-excess, but does NOT identify its exact formula. The historical trainer and trajectory logs are unavailable, so the column-excess control is hypothetical and the continuation is explicitly not a historical reproduction. The checkpoint stores Optax moments; the published legacy AdamW uses decay outside the learning-rate multiplier. All arms therefore start with identical newly initialized moments and released weights. No GPU or cluster resources were used.

## Frozen objective check

Exhaustive DP over each Gold100 shortest-path DAG computes the highest discounted return achievable by *any* shortest solution, not only an arbitrarily chosen Gold path. Compare the actual MCTS path to that upper bound on shortest-path reward.

| Gold21 actual path | Gates | Hamming/n | Hypothetical column-excess/n | Unshaped −1 |
|---|---:|---:|---:|---:|
| Informed MCTS | 10 | −10.4189 | −7.6467 | −7.7348 |
| Best shortest, separately for each reward | 9 | −12.5891 | −7.5192 | −6.8028 |

A genuine objective mismatch exists under the current public shaped reward: the longer actual solution beats every shortest path. This is not evidence of inability to access a path that maximizes its reward. Under the plausible alternate shaped reward the shorter solution is slightly better. For the current Hamming definition, this witness occurs in one of 100 informed MCTS paths (Gold21); for the hypothetical column-excess reward it occurs in two (Gold33 and Gold94). No longer solution can beat its shortest counterpart under the unshaped objective. Gold21 mixed MCTS also takes 10 gates, a real gate-count gap under the current unshaped objective. Exact action sequences, reward per step on Gold21 and 23, all 200 paths and objective DP comparisons are preserved in reward_audit.json.

## Continuation diagnostic

Test whether a broader search-action distribution can consolidate competence into the native policy. Current mixed objective, 64 updates per arm, identical original weights, training batch, random candidate reset stream (25 IID legal row CNOTs), optimizer/reset convention, seed, 4,096 native decisions and 204,800 simulated transitions each. Different episode lengths consume different numbers of the same pregenerated legal starting stream. Gold/fresh heldout roots excluded from training decision states: observed zero collisions. Distances used only for audit/eval, never policy targets. Frozen initial comparator and strong T4 best-of-50 terminal-verified proposal baseline included; not a new training method.

| Policy | Fresh q0 shortest-action mass | Fresh greedy optimal /100 | Fresh MCTS50 optimal /100 | Fresh T4-50 optimal /100 | Gold greedy optimal /100 | Gold MCTS50 optimal /100 | Gold T4-50 optimal /100 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Initial | .75939 | 76 | 88 | 97 | 77 | 83 | 97 |
| Gumbel1 | .75815 | 79 | 88 | 98 | 76 | 84 | 96 |
| Gumbel4 | .76568 | 82 | 86 | 97 | 74 | 86 | 96 |
| Gumbel8 | .75467 | 79 | 88 | 95 | 75 | 86 | 96 |

All native greedy and MCTS evaluations solve 100/100 (optimality is separate). Gold root q0 was .73444 initial, .73445 G1, .71917 G4, .73018 G8. G4's modest fresh greedy improvement does not survive Gold; it loses root optimal-action probability mass there. None beats the strong frozen proposal baseline on both panels.

### Inspect the actual trajectory actions

| arm | completed episodes | mean completed gates | unique decision states | selected native p<.001 | of these, exact shortest action | all selected exact shortest actions | probability mass on shortest actions in search target |
|---|---:|---:|---:|---:|---:|---:|---:|
| G1 | 479 | 8.046 | 3236 | 0 | 0 | 4013/4096 | .97987 |
| G4 | 443 | 8.664 | 3339 | 318 | 144 | 3775/4096 | .97528 |
| G8 | 305 | 12.095 | 3427 | 1330 | 394 | 2969/4096 | .96640 |

This is a genuine exposure intervention, not a failure to alter exploration. G4 executes 144 formerly very-low-probability shortest actions, G8 executes 394; G1 executes none. Yet wider exploration also creates many unproductive actions, fewer completed episodes, and less efficient training trajectories. The post-training greedy and proposal battery supplies no convincing evidence these new actions consolidated into a distinct unassisted capability.

A fidelity correction masks terminal V to zero for heldout MCTS, following published validation. All 4,096 per-arm archived training policy logits and losses reconstruct exactly, final q0 reconstructs exactly, and corrected MCTS produces the identical 200 action sequences for each checkpoint. Thus none of the reported scores depend on the initial evaluation discrepancy. See pilot_audit.json and corrected_mcts_*.npz.

## Cull recommendation

Increasing Gumbel scale is established exploration, not an original method (Gumbel MuZero: https://openreview.net/forum?id=bERaNdoegnO). Search expansion and replay of discovered states are also not inherently novel (Sampled MuZero: https://proceedings.mlr.press/v139/hubert21a.html ; Go-Exploit: https://arxiv.org/abs/2302.12359). The independent council's temperature-only 50-proposal baseline and algebraic symmetry controls outperform source-style search on frozen weights, culling generic search novelty. This controlled short training experiment shows actual rare-action exposure but no distinct consolidation signal; do not scale merely to rescue a preferred hypothesis. It does not establish that all longer training or other mechanisms are futile. The informed objective discrepancy is a specific alternative explanation that should prevent interpreting Gold21 as evidence for inaccessible mathematical ability.

## Reproducibility

Local CPU runtime 71.56 seconds for pilot (individual training loops 9.06, 10.08, 22.10s; rest evaluation and compilation). JAX 0.10.2, mctx 0.0.71, NumPy 2.4.6. Training seed45230, eval45231. Source and oracle dependencies: /tmp/alpha-cnot-research pinned above; /tmp/alphacnot-jax; /tmp/alpha5_dist.bin and /tmp/alpha5_union.bin generated by the prior alpha5_graph.cpp exact BFS/shortest-union audit (the old experiment's module alpha5_access.py). Compact archives preserve train roots, decision states, actual actions, native logits and targets, all test trajectories and exact replay. No bulky checkpoint duplication; final weights can be reconstructed from the released frozen checkpoint and raw targets using pilot_audit.py. SHA256SUMS inventories these files.

## Rare selected actions: exposure is not the same as a teacher signal

Registered follow-up in PLAN.md; exact reconstruction from archived gradients only. All 128 updates reconstruct recorded logits and losses exactly. For each actually selected action with native p<.001 and exact shortest-descending destination, record native pre/post/final probability, the actual MCTS teacher target and every repeat occurrence of that state/action. All 538 rare optimal occurrences retained.

| Metric | G4 | G8 |
|---|---:|---:|
| Rare shortest action occurrences | 144 | 394 |
| Teacher weight positive | 144 | 394 |
| Teacher weight >1% | **0** | **0** |
| Teacher weight > native p | 62 | 145 |
| Median native probability before | .0001824 | .00001672 |
| Median teacher probability | .0001482 | .00001093 |
| Median immediate post/pre | 1.00019 | .99782 |
| Median final/pre | .95792 | .99122 |
| Immediate probability increased | 73 | 189 |
| Immediate increase, final below pre | 28 | 53 |
| Same state/action selected more than once | 1 | 10 |

**Actual selected action and the teacher's policy target are different.** All selected rare optimal actions received positive teacher mass, but none received as much as one percent. This supports failure of distillation to meaningfully promote the novel executed action in the first place, rather than a systematic pattern of initially learning a rare action and forgetting it. These target weights are not exact measures of the isolated parameter gradient; the batched update affects many states and actions jointly. The very small immediate changes and infrequent repeated visits reinforce the distinction.

Concrete cases (selection rules preregistered, full rows in rare_replay.json):

- G4 highest teacher mass, state12430290, action12, distance9, update20, batch36: native .00066267, teacher .00624109, immediate .00066770, final .00097549. A rare move is actually executed despite the target remaining below one percent; minimal immediate learning, still very rare after training.
- G8 highest teacher mass, state14921781, action17, distance9, update12, batch38: native .00041629, teacher .00769067, immediate .00045324, final .00115924. Similar outcome.
- G8 largest immediate gain, state17568295, action0, distance5, update1, batch3: native .00039643, teacher .00039983, immediate .00052027, final .22953485. State/action appears once. A striking outlier: final native probability is 579× higher despite negligible explicit teacher increase. This is consistent with shared-parameter generalization/interference, not direct repeated reinforcement; not enough to establish why.

Do not equate simulation/visit diversity with the *effective training distribution*. A future study of consolidation would have to separately vary which terminal-verified action/path receives policy target mass, while retaining native reward and equal search budget. This observation alone does not establish novelty or justify more training here.

## Offline causal target pilot: local promotion, no global improvement

The rare-action audit motivated a controlled causal treatment of the policy target. Preregistered in PLAN.md; fixed archived G8 behavior states/actions, V targets, optimizer and updates; mix the executed action into the original target with fixed weight .25. Either all states on completed successful trajectories ("success") or only states where actual remaining discounted native return exceeds selected action's MCTS V target ("better"). This uses only terminal reward and the native target—not exact shortest labels, which are used for analysis only. Completed 305 episodes covering 3,689/4,096 decisions; better-return criterion selects 1,287. Among 394 original rare shortest-action occurrences, 344 are on completed trajectories and 119 meet the better-return criterion. Other states receive their original teacher unchanged.

| Arm | Old fresh q0 | Old fresh greedy /100 | Gold q0 | Gold greedy /100 | New fresh q0 | New fresh greedy /100 |
|---|---:|---:|---:|---:|---:|---:|
| Original replay | .75467 | 79 | .73018 | 75 | .72935 | 78 |
| Success mix | .73651 | 78 | .71171 | 79 | .68304 | 73 |
| Better-return mix | .75591 | 80 | .72713 | 77 | .71589 | 75 |

| Arm | Old fresh MCTS / T4 optimal | Gold MCTS / T4 optimal | New fresh MCTS / T4 optimal |
|---|---:|---:|---:|
| Original replay | 88 / 95 | 86 / 96 | 82 / 97 |
| Success mix | 90 / 96 | 85 / 96 | 84 / 95 |
| Better-return mix | 91 / 96 | 85 / 96 | 82 / 97 |

| Rare-optimal occurrence group | Original median final/pre | Success mix median final/pre | Better-return mix median final/pre |
|---|---:|---:|---:|
| All 394 | .991× | 8.069× | 2.019× |
| Completed success (344) | 1.009× | 8.528× | 2.191× |
| Better return (119) | 1.045× | 8.713× | 4.724× |

These are paired final probabilities against the original behavior's pre-update native probability, not new-arm behavior probabilities. Median immediate ratio (after vs before within same arm) on all rare actions was .9978×, 1.1088×, 1.0336×. Thus adding effective target mass causally promotes the observed rare optimal actions; but **does not produce additional global competence**, and success-only especially damages the independent fresh bank. Merely making unusual actions learnable is insufficient because it also promotes suboptimal behavior. A single replay policy is not an on-policy comparison; no global impossibility conclusion. Original controls reproduce exact logged losses/logits; same 4,096 decisions and 64 optimizer updates in each arm; no new training search. Evaluation on 300 roots per arm, including 100 independently generated seed45232 roots disjoint from archived decision states and earlier banks, plus existing old fresh and Gold as evaluation-only. Full masks/returns and per-action probabilities stored in target_pilot_masks.npz and target_*_rare.npz, all test trajectories in eval_target_*.npz; summary target_pilot.json. CPU wall31.65s. No GPU.

Cull straightforward outcome-weighted imitation as a general intervention in this setting; no additional scale. The experiment's contribution is a causal distinction: visitation, effective target exposure, and global skill are three different things. This particular target promotion moves the second without reliably moving the third.

Raw case check (post hoc, largest promoted final probability increase per treatment, and worst independent fresh q0 delta): success mix strengthens previously identified rare state17568295/action0 from original-replay final .229535 to .319915 (its original native p=.0003964); better-return mix raises state17070721/action9 from original replay .035988 to .136477 (original native p=.0003671). Both treatments nevertheless damage the same fresh root 28735459 (distance7): exact native shortest-trajectory probability q0 drops from .856071 to .188815 (success) and .359194 (better). All three greedy policies take actions9,18 initially, reaching state28710979 at remaining optimum5. Original then takes action3, reducing distance to4; both promoted policies take action10 instead, moving to state28645443 still at distance5 (neutral move). The original completes in 7 gates, both modified policies in8, with all subsequent greedy moves shortest-descending. q1 (probability of solution with allowance for one neutral step) remains .999999, .999389, .999958 respectively. Hence this loss is not task completion collapse: it is a concrete neutral detour induced elsewhere in the shared policy. The promoted rare actions and damaged test-state action belong to different states, and this is evidence of a tradeoff, not proof of direct causal attribution to an individual training example.
