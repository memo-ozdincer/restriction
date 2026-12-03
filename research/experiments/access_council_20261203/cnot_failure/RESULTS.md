# Actual frozen AlphaCNOT: failure-only conditional paths and terminal state equivalence

## Native access result (registered frozen gate passes)

Actual released GL4 exact-identity mixed checkpoint, unchanged weights from prior zero-update ordinary control; same earlier heldout91 rare native roots, fixed exact budget5/6 (actual shortest distance only used as feasibility category). All proposals complete legal paths, terminal identity only. Exact path trie excludes solely previously verified failed complete trajectories; no prefix pruning and successful repeats retained. All-outcome arm also excludes successes. Positive remaining masses computed recursively in log semiring, never subtracting nearly equal masses. Terminal-state variant excludes only previously verified failed terminal matrix, not prefixes; full native forward distribution and conditional backward path sampling preserve exact Markov path law conditional on remaining endpoints. No target oracle during generation, but expensive full finite-state DP.

| Arm | First hit ≤16 | ≤32 | ≤64 | ≤128 | ≤1024 | Median first hit (solved roots) | Max first hit |
|---|---:|---:|---:|---:|---:|---:|---:|
|Native T1|0|0|0|0|0|—|—|
|Native T2|1|1|1|1|4|380.5|517|
|Native T4|3|4|5|7|15|242|1020|
|Native T8|14|22|29|38|62|75.5|900|
|Failure-path T1|28|54|74|86|**91**|26|665|
|All-path T1|28|54|74|86|91|26|665|
|Failure-endpoint T1|57|81|87|89|**91**|11|176|
|Original uniform legal whole-frame T1|91|91|91|91|91|1|3|

All91 solved under both failure-only approaches, including29 roots missed by **every** ordinary native T1/2/4/8 arm at1024. Registered native coverage gate +20 roots over strongest ordinary passes. Frame baseline already solves all91 by3, so **no superiority to known overall solver**. One call per gate conceptual, all arms same93,184 proposals (91×1024) and same root horizons. Shared policy logits precomputed once all20,160 states; endpoint full DP separately charges 123,863,040 Markov transitions, conditional backward sampling, positive-mass tree arithmetic. No inference speedup claim; exact classical BFS on this tiny finite graph already solves all tasks.

| Arm | Total successes (including repeats) | Distinct successful paths (sum per root) | Repeated failed paths | Repeated failed endpoints |
|---|---:|---:|---:|---:|
|Native T1|0|0|92,939|93,001|
|Native T4|180|22|92,031|92,556|
|Native T8|1,319|142|87,642|90,214|
|Failure-path|85,877|133|0|5,068|
|All-path|433|433|0|74,668|
|Failure-endpoint|90,894|134|0|0|
|Frame T1|75,986|497|15,768|16,698|

Failure/all path exactly identical proposals through first success using same random uniforms. Retaining successful repeats does NOT discover more distinct successful circuits; all-path explores more positive modes. The difference is persistent reward support after a success, potentially important for learning. Ordinary native T1 repeats the same failed path on99.74% of proposals. Semantic endpoint exclusion removes many distinct paths ending at the same failure and reduces first-hit median, at much higher environmental computation cost.

Numerically exact target mass retained under failure-only exclusion; conditional success probability = native q / remaining mass. Across roots median conditional q before proposal16/64/256/1024: failure-path .000137/.92369/.99118/.99801; failure-endpoint .84890/.99069/.99839/.99967. These are consequence of removing dominant failure mass, not model learning. Goal endpoint native rank median11,max169.

## Raw exact rank witnesses: deterministic top-probability search rival remains strong

Independent packed replay of all745,472 proposals (8 arms), full truth-table verification of every success. For three fixed outcome witnesses, independently enumerated every possible complete path (12^5=248,832 or12^6=2,985,984), summed actual native probabilities by endpoint, verified DP and exact trie/tree retained log mass at multiple checkpoints. Agreement log-space <1e-9. Finite precision numerical exact enumeration, not symbolic real arithmetic.

| Root | Native exact log q | Goal endpoint probability rank | Best valid path probability rank | Failure-path first proposal / path rank | Endpoint failure first proposal / path rank |
|---|---:|---:|---:|---:|---:|
|7723|−60.4231|16|31|32 /31|18 /31|
|14674|−99.4130|148|483|481 /483|147 /483|
|15168|−90.2945|117|652|665 /652|122 /652|

Root7723 actual strict d5 success q≈5.74e−27; native T1/2/4 zero at1024, T8 first284. Failure-only first32 and979 total hits, all-outcome first32 and2 total; semantic failure endpoint first18 and1001 hits. Native best correct path absolute rank31. The tiny native success probability coexists with surprisingly low **rank** after enumerating dominant failures. This is strong evidence for practical native sample-access bottleneck, but exact deterministic top-k complete path ordering is an obvious rival (best valid ranks above), and [UniqueRandomizer](https://arxiv.org/abs/2002.09067) is direct conditional nonreplacement precedent. No method novelty based on trie arithmetic or finite endpoint DP.

## Provenance
All local frozen computation, 16.09s runner wall on6 workers, no cluster allocation for this part. Actual source inputs and original model hash in provenance.json, all91 raw compressed proposal files and independent audit. Prior released model legal frame action mapping checked by actual original native replay. All sampled proposals and excluded failures accounted. Outcome-triggered training follow-up separately approved and registered in training/PLAN.md; not treated as confirmed from frozen result alone.
