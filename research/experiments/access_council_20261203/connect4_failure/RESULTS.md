# Archived Connect Four failure-only access — CULL
Full predeclared frozen diagnostic completed locally CPU in7.37s. No training or cluster allocations. Actual archived terminal-RL checkpoint1024 from transfer_rl, same 37 predeclared originally starved independent heldout roots. Opponent explicitly changed from uniform-over-WDL-optimal to deterministic lexicographically first WDL-optimal move; same opponent across comparisons, actor never gets minimax target actions. All37 remain q<.001, mean deterministic q=.0001021655 vs original uniform-optimal mean.0000929223. Gate passed: median expected repeated-failed-path fraction among64 ordinary T1 draws is98.146%, not mere diffuse tiny probability. Exact complete support across37 has6,672 trajectories (746 win), all legal actor probabilities positive; max per root1,567. Full enumeration6,111 actor decision nodes and24,621 actual moves,0.475s local; additionally exact opponent WDL computation. This is a bounded diagnostic, not a scalable sampler claim. Every path mass computed without outcome-dependent pruning; sampling excludes only previously observed complete terminal failures, never failed prefixes.

## Frozen access comparisons
Eight fixed RNG streams each of37 roots; 296 root-trials, nested proposal budgets64 and512. Ordinary T1/T2/T4 scale normalized actor probabilities; uniform legal is powerful simple exploration comparator, not trained baseline. Exact conditional failure-only and all-outcome coupled exponential clocks as in PLAN; first success necessarily identical (no difference before first winning sample), verified on all296. Successful paths only retained in failure-only, not reinserted in all-outcome. All-outcome exhausts finite support early on many roots; actual proposal counts clearly recorded, no padding.

|64 proposal ceiling|Any win /296|Successes|Distinct wins across root-trials|Repeated failures|Actual proposals|Physical moves|
|---|---:|---:|---:|---:|---:|---:|
|T1|1|1|1|18,294|18,944|68,224|
|T2|48|78|65|17,725|18,944|69,038|
|T4|131|568|257|16,034|18,944|73,005|
|Uniform legal|286|2,243|1,210|11,303|18,944|86,438|
|All-outcome exclusion|280|2,711|2,711|0|12,144|100,913|
|Failure-only exclusion|280|13,847|513|0|18,944|124,339|

Mixed terminal groups count exactly equals rooted access in this panel. At512, T1/T2/T4/uniform/conditional rooted counts14/102/221/295/295. Failure-only successes140,115/151,552, but only749 distinct winning paths across root-trials; uniform18,034 successes and3,387 distinct; all-outcome4,937 distinct wins in33,376 proposals before support exhaustion. Failure-only maximizes repeated positive feedback rather than fresh successful exploration; cannot infer effect on policy gradient without training. Primary predeclared ≥20pp access gain over strongest ordinary control fails: uniform already286/296 at64 and matches295/296 at512. Small uniform advantage not statistically inferred here, but no claimed access improvement.

Exact ordinary predicted any-win counts across296 atK64:1.90/51.48/142.52/282.20 (T1/T2/T4/uniform); observed1/48/131/286 plausibly calibrated. Mean exact single-rollout q=.00010217/.0045674/.029078/.11864. At512 predicted13.39/104.71/220.69/295.87 vs14/102/221/295. Direct original policy is extremely peaked but weaker temperature/uniform already expose winning trajectories at very small budget.

## Raw witness: original archive index101
Previously documented sequence46325463747662725717463411472. WDL-winning, 160 deterministic-opponent paths,32 winners. Actual dominant losing path `35` has probability.99906897; total winning mass.0009246473. Trial0:
- T1 repeats that same failure for all64 proposals, zero successes,128 physical moves.
- Failure-only and all-outcome both first win proposal2 after exact exclusion of one observed failed path; all-outcome23 distinct wins by64; failure-only63 successes but only5 distinct, after only1 failed path (429 moves).
- Uniform legal first win3,5 successes,3 distinct.
Thus a genuine conditional access effect on this root, but exploiting one lucky found success repeatedly is not exploring all useful winning realizations and the simple uniform policy already gets gradients.

## Independent audit and verdict
Independent matrix-column implementation independently solves exact minimax WDL on76,289 distinct cached states, reproduces deterministic opponent tie break, enumerates all6,672 paths and every terminal outcome. Reconstructs and independently checks all791,136 actual proposals,3,686,332 moves, exact summary and failure/all-outcome exclusion semantics and paired first-success identity. Audit3.72s, verified.json. No training or additional experiments. This is a sharp cross-domain negative: repeated failure bottleneck exists but may be completely addressable by simpler exploration. The all-outcome mechanism is directly prior art [UniqueRandomizer ICML2020](https://proceedings.mlr.press/v119/shi20a.html); failure-only differs only by retaining successful complete outputs after observed verification. No novelty claim or evidence of meaningful training advantage here. **CULL frozen access method as necessary for Connect4; stop.**
