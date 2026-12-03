# Spend limited compiler passes on additional neural drafts or on reworking old drafts?

On 100 fresh uniform eight-wire targets, eight neural drafts and one five-wire compilation per valid draft gave 18.67 gates per target. Four drafts compiled forwards and then backwards gave 18.92. At essentially the same number of compiler invocations the four-draft variant saved about half the learned decisions, but yielded 12 shorter, 65 equal and 23 longer circuits. All roots in these two arms finished.

| Drafts and passes per draft | Actual compiler calls | Learned decisions | Mean gate cost |
|---|---:|---:|---:|
| Four × two, reverse second | 780 | 9,122 | 18.92 |
| Eight × one | 779 | 18,286 | 18.67 |
| Eight × two, reverse second | 1,558 | 18,286 | 18.46 |
| Eight × eight, keep refining the current best | 6,232 | 18,286 | 18.31 |
| Eight × eight, restart each view from the raw draft | 6,232 | 18,286 | 18.26 |

With the eight proposals already generated, one extra backward pass shortened 20 of the 100 portfolio winners and cost 581,471 extra local table probes. Repeatedly running the unchanged deterministic compiler saved nothing. More work per draft has value but reworking four failed to match the quality of obtaining eight. At eight passes, starting over from the raw circuit gave slightly shorter circuits at far higher probe cost (10.87 million versus 4.45 million). This limits any claim that a particular rework schedule is best. A single-draft arm failed once; all such arms are charged 101 in the saved summary and are excluded from this table.

Reversing a CNOT list realizes the inverse linear function. Swapping every gate's control and target realizes the inverse transpose in the same order. These maps can be inverted after equivalent rewriting, allowing the same optimizer another view of a circuit. The first pass is shared in meaning for all arms. Subsequent legal topological shuffles only move commuting gates. All 256 inputs were checked for every candidate in each treatment. Search counts are arm-specific. Timing a generation of eight jointly cannot establish latency for four.

Study base 826fecc1, unrelated shared-worktree changes. Frozen public identity-mix eight-wire AlphaCNOT, seed 472891, same eight frames and compiler as the earlier study. The archived panel records the model SHA-256, matrices, successful and failed proposals, per-pass returned paths, table lookups and native compiler microseconds. One Apple CPU host, no training. Missing local Lean/cluster training stack in project preflight was immaterial to these existing NumPy and C++ entry points. Compile the existing windows.cpp with -DLOCAL_WIDTH=5 and -O3 -std=c++17, then run run.py with the seed and executable path in the earlier AlphaCNOT environment. [Registration](PLAN.md) · [All raw and returned paths](panel-472891.json.gz) · [Per-target comparisons](summary-472891.json)
