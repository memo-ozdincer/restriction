# Harder task acquisition: feasible-output grammar produces ~8.5× fewer verifier proposals

CPU job3013368 def-zhijing debug, 192 allocated cores, COMPLETED31s exit0, four single-thread independent arms. Same actual failed source, paired n8 root/uniform digests, 500 updates ×16 roots ×2 terminal goals, same native self-generated first-success likelihood, no demonstrated target labels. Legal arms restrict to all mathematically feasible permutations and enumerate every one of 40,320 scores each root-task; full topk is strong deterministic Cartesian search, T4 ordinary IID. All stop on first actual terminal success. No target-based ordering. Fixed native greedy evaluation without legal grammar, without exclusion or external re-encoding.

| Method | Actual complete verifier proposals | n8 exact p2 cycle/random/changed both /128 | n16 p2 | n64 p2 | Training process wall |
|---|---:|---:|---:|---:|---:|
| Full T4 stop |1,023,459|0/1/0|0/0/0|0/0/0|5.73s|
| Full deterministic top-k |686,579|123/125/126|122/116/112|12/21/10|11.15s|
| Legal deterministic top-k |**81,018**|127/127/128|123/125/118|13/22/15|9.00s|
| Legal stochastic unique |81,436|127/127/127|124/125/118|13/23/16|15.46s|

All p1 n4–16 exact; n64 full-topk126/126, legal-topk128/128, legal unique128/127. Legal arms recover ~7,463 nonidentity p2 training roots vs full topk~2,700 and T4 only1. Both legal arms reduce verifier proposals ~8.4–8.5× versus strong full-top-k and~12.6× versus T4, but they score **5,160,960,000 pair-logit terms each** (all 40,320 legal permutations×8×16,000 root-tasks), compared with ~29.23M heap scoring terms for full-topk. Vectorized enumeration happens to have comparable process wall on this small panel; no end-to-end resource or scaling advantage claim. Grammar requires feasible output set and is not intrinsic to arbitrary functions, known constrained search, not a new generic method.

## Actual acquisition chronology

| Method | First nonidentity p2 found, update (zero-based) | Cumulative p2 verifier calls by that update | First batch with mean native nonidentity q≥.9 |
|---|---:|---:|---:|
| T4 |445|905,419|never|
| Full top-k |195|397,818|377|
| Legal top-k |**1**|**4,034**|162|
| Legal unique |**1**|**4,034**|162|

The frozen full-output n8 bank showed no actual failure-only or ordinary successes, but full topk eventually finds sufficiently many train roots during 500 updates: the gate was not proof of impossible acquisition. Legal grammar dramatically moves first actual success earlier. This explains proposal savings without relying on positive reward aggregation alone. Initial native feasible mass near1, so benefit is mostly removing infeasible high-ranked tail after known failed maps. Strong deterministic rival matches stochastic legal arm, no unique stochastic mechanism.

Independent verifier checked all1,872,492 actual complete proposals and all301,056 heldout label entries, all legal sampled paths are distinct within each root and feasible, no duplicate in full topk; 2,241 legal-topk archived snapshot candidates exact full legal enumeration order and8,035 full-topk snapshot scores monotone. Exact source/root/uniform digests match. Gumbel arm law by code, not independent full RNG replay; no claim otherwise. Source/remote artifact hashes verified. 

**Decision:** useful narrow harder-task proposal-efficiency finding; native heldout n8 performance only slightly above strong full-topk, primary significant-better-than-both gate not established, n64 poor; cull broad superiority/new method and further scale. Stronger ordinary grammar constraints can account for much of access intervention, important boundary on generic failure-only claim.
