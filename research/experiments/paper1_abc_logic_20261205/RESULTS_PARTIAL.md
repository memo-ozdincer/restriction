# EPFL actual compiler probe (partial snapshot, run in progress)
Use isolated ABI-adjusted Homebrew Yosys 0.71 bottle's real ABC 1.01 (compiled Nov12 2026), pinned public EPFL source 82d8cc6910419298e713a46644ed59fd3df53038 from https://github.com/lsils/benchmarks. See PLAN.md. First batch aborted operationally because default write_aiger stripped primary input symbols; by-name CEC failed miter construction. Fixed only symbol-preservation option (-s), preserved initial failure folder, then restarted unchanged protocol.

In first 4 completed circuits, all 108 candidates pass default ABC combinational equivalence checking. Pareto over mapped 6-LUT count and level depth:

| Circuit | exhaustive best count/depth (may differ) | raw top4 recall | raw top8 recall | fixed three classical script recall |
|---|---:|---:|---:|---:|
|adder|257/51|100%|100%|100%|
|bar|512/4|100%|100%|100%|
|max|776/32|0%|33.3%|33.3%|
|sin|1452/35|0%|0%|50%|

All generation and final costs real ABC process wall plus CEC. Reference is finite all-scripts portfolio; no global optimum claim. For max, exact final front `[(776,40),(793,39),(795,38),(798,35),(805,33),(813,32)]`; fixed resyn2/direct/dc2 cover 2/6 points, raw top8 2/6 (different points). Primary evidence: rank inversion survives in actual logic synthesis beyond CNOT, but strongest fixed script wins count on max and sin; response depends on mapped objective. Adder and bar both singleton fronts: no automatic need for extra search. Exact independent SAT-only audit of one witness per distinct vector on first four roots: 7/10 passed at10s cap; others inconclusive/nonpass, original default FRAIG+SAT succeeded for all 108. No neural training, learned solver or hardware delay claim. Mapping depth is LUT levels, not measured delay.

Remaining large CEC roots may be censored at the registered 30s per-call timeout; no invalid candidates count as successes. Current machine and model paths are local only; setup below: `brew fetch --force-bottle yosys`, extract bottle in temporary dir; `install_name_tool -change '@@HOMEBREW_PREFIX@@/opt/readline/lib/libreadline.8.dylib' /opt/homebrew/opt/readline/lib/libreadline.8.dylib .../yosys-abc`, ad-hoc codesign executable. No global installation.
