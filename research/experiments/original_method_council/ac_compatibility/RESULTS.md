# Failed trajectories can combine, but fresh continuations are much stronger

Registered [plan](PLAN.md), [script](run.py), [raw cases](results.json), [local exact follow-up](local.py), [raw local traces](local.json). No training. Local Mac CPU, Python3/NumPy, graph hash exactly matches released 350356-state cap11 environment. 14.3s first run. Historical evaluation only. 571 distinct failed native action words across 91 seed/root groups (all legally replayed, no terminal hit in 64 actions); 64,346 same-state seams excluded because deterministic graft cannot change the outcome at them. 169,888 unequal-state crossings for each arm. Every crossed success independently replayed in string operations.

| Continuation | Native artifact wins | Illegal suffix | Suffix calls |
|---|---:|---:|---:|
| Actual other failed attempt |13|143507|1058853|
| Shuffled same action multiset |36|160424|541482|
| Fresh native common policy |2037|0|5060877|

The unequal counts of calls reflect early illegality/termination, not compute-matched training. Even per executed call, fixed old action suffixes are worse than shuffle and fresh sampling. There are literal examples of two failed attempts producing a successful cross, but the evidence **kills the broad hypothesis that their archived tails carry special transferable value in this domain**. Many action words cease to be legal after grafting. Cases: seed43 roots6780 (4 wins),41245 (7 wins), seed44 root298948 (2 wins). No positives in seed42/45. The hard root298948 had 254 fresh wins; the cross is unnecessary.

## A revealing counterexample to our own direction: the model is two moves from victory and won't take the entrance

Root41245, seed43, `(xxyXX,YXY)`, exact shortest distance5. Two failed sources each use 64 legal actions. First cross win takes A's first three actions `[5,5,2]`, leaving `(y,YX)`, then B's suffix from a DIFFERENT state `(y,YXYY)`, until terminal `(y,X)` at length12. At this root the fixed bank produces 7 crossed wins and 14 shuffled wins, against 0/3026 fresh common continuations on the matched seams. This is not a sophisticated suffix: the recipient state is already two moves from terminal. Exact dynamic programming under frozen probabilities with original 61 remaining steps gives:

| Frozen policy | P(solve root within64) | P(solve seam within61) | P(action0 at seam) | P(solve after action0) | P(action3 at seam) |
|---|---:|---:|---:|---:|---:|
| Common |3.482e-5|8.020e-5|3.708e-5|.95669|.92436|
| Mature ordinary |1.583e-7|1.383e-6|3.123e-7|.99952|.97921|
| Mature adaptive |3.130e-5|2.979e-5|3.616e-8|.99998|.99711|

Action0 transforms `(y,YX)` into `(X,YX)`, a state the mature models solve almost certainly. All trained models systematically avoid it. Here is the actual greedy mature adaptive trace:

`(y,YX) → (y,YXY) → (y,YXYY) → (y,YXYYY) → (y,YXYYYY) → (y,YXYYY)`

The model keeps lengthening the second relator, then oscillates. The highly competent continuation exists in the immediate neighborhood, but no reward is reaching the single choice which activates it. Ordinary training and the old exposure intervention both make the crucial action less probable in this particular instance, despite improving the successor policy. The common action0 probability is already tiny; adaptive reduces it by ~1000x. The same bottleneck can coexist with high competence elsewhere: root6780 adaptive root q .98939 despite the crossed seam q .00208 and distance10. Root298948 is a counterexample where the common seam immediately reaches goal with prob .84904 and fresh continuation q .97363, so not every rare cross needs special machinery.

This is stronger motivation for **discovering how an existing policy can be made to encounter and exploit abilities it already possesses** than for grafting old action words. It is not a proposal to reward distance reduction, expose an oracle solution, or train on evaluation data. Exact distance and reachability are diagnostics only. An action-level branching method would face direct precedent in MCTS, counterfactual action credit and exploration; do not simply implement one and call it new. No training is justified by this negative graft comparison. A new method would have to reach the missing entrance without a supplied action0 and without rewarding its proximity to goal.
