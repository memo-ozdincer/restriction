# Shared parent frozen state: causal reusable z, but no cost advantage
87 nonisomorphic uniquely solved child pairs; remove changed clue to obtain an underdetermined parent. Both unique child solutions witness >=2 parent completions. Parent computed once, no child value available, at fixed2 or8 steps. Every parent-aware method gets exact free acceptance of already valid decoded parent solution (22/174 child queries at age2,32/174 at age8). Remaining branches evaluated via fixed16-step exact verifier trace; family costs count parent once plus both branch first hits, every attempted branch capped16. No gold answers injected, same actual TRM checkpoint and stock bit parity.

| Method | Solved both /87 | Solve-all ≤8 total ticks | ≤12 ticks | Median solved family work |
|---|---:|---:|---:|---:|
| Independent cold |74|60|66|4|
| Independent cold GAR |62|44|53|6|
| Parent2 decoded + cold unresolved |74|51|63|6|
| Parent2 dynamic GAR |69|44|55|7|
| Parent2 dynamic GAR, shuffled z |73|55|64|7|
| Parent2 reset y, retain z |43|31|35|6|
| Parent2 reset y, shuffled z |32|24|27|6|
| Parent8 decoded + cold unresolved |74|0|46|12|
| Parent8 dynamic GAR |68|0|36|12|
| Parent8 dynamic GAR, shuffled z |73|0|44|12|
| Parent8 reset y, retain z |32|0|19|12|
| Parent8 reset y, shuffled z |8|0|4|12|

**Primary cost gate FAIL.** Native cold wins; even charging only incremental work, dynamic GAR z from unrelated parents can match or outperform aligned z. Free decoded parent solutions explain some apparent reuse and do not give a cost advantage.

**New causal mechanism:** Under deterministic full y reset, aligned z has strong puzzle-specific value versus same-age z from the next unrelated parent, with no other changes. Parent2 unresolved solves96/152 aligned vs62/152 shuffled; parent8 70/142 vs15/142. Thus useful latent z information exists, but current frozen state transport cannot access it efficiently, and random y resampling can erase the distinction. This is a concrete motivation to train a compact edit-conditioned state transporter with capacity-matched decoded-only and cold-trained controls—not just tune delta gain. Its target must beat total parent+child work and preserve causal effect vs shuffled sources. Neither the frozen failure nor this observation alone establishes practical reuse.

Raw compressed exact hashes, per-step grids/Q/latent statistics and all first-hit family work records retained. Native compute job1488926 H100 def-zhijing,46s allocation /27.58s model. No model weights changed; actual parent cache evaluated once for all diagnostics at8 steps and includes age2 states, theoretical early policy costs2. Both child families and parent input exact generated data, not official benchmark accuracy. No runtime claim vs classical Sudoku solver. Prior art GAR and ICS explicitly relevant. 
