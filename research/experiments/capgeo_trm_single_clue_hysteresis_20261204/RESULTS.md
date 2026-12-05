# Non-isomorphic single-clue revision: broad stale answer and given-cell gate
**Main result:** unique old and edited solutions generated independently of neural outputs, exactly one changed clue, sorted clue-count histogram changes (rules out rule-preserving digit/row/column/band/stack/transpose symmetries), new solution not mere global relabel. 87 of 128 archived public roots have eligible mutation, 41 rejected before inference. All 87 pairs exact unique in independent C++ and Python solvers. Solution changes median23 cells (range4–46). Generated challenge, not official heldout benchmark accuracy. Actual frozen TRM 5.03M, native original75/87 and edited cold79/87. 70 qualify age16 (old exact at switch and persists through unchanged horizon; edited cold exact ≤16). Every qualified warm trajectory repeats exact old solution at every single post-edit tick; no new correct output, and **Q falsely accepts all70** final states despite actual changed clue violation.

| Intervention, same16-step cap | Qualified exact /70 | All87 final | Median persistent correct tick (qualified) |
|---|---:|---:|---:|
| Cold native |70|79|2|
| Warm all |0|0|>16|
| Full reset y, retain z |35|45|16|
| Reset z, retain y |0|0|>16|
| Prior fixed 2× gain, first2 ticks |3|5|>16|
| Prior fixed 4× gain, first2 ticks |35|46|16|
| Wrong sign gain |0|0|>16|
| Conflict-local deterministic y reset (changed clue + currently violating old cells in row/col/box) |0|1|>16|
| Conflict-local reset + 4× gain |41|51|12|
| Warm GAR-style blank-cell resampling, seeds 604521/2/3 |1 / 0 / 2|1 / 0 / 3|>16 all|
| Cold GAR-style (reset both, same blank-cell draws) |65 / 66 / 63|79 / 77 / 77|3 / 3 / 3|
| **Dynamic GAR (retain z, resample blank y + reset changed given y slot)** |**65 / 64 / 59**|78 / 78 / 70|**2 / 2 / 2**|
| Same-answer added implied clue |70|84|1|
| Same-answer + gain2 / gain4 |70 /70|85 /85|1 /1|

GAR v2 Appendix A defines isotropic random per-fillable-slot y at initial y norm; this experiment implements the same boundary perturbation with three common draws across warm, cold, and dynamic comparison. The cold variant resets every state before resampling; continued warm leaves given y and z untouched. Dynamic differs from warm by exactly one changed given y slot set to initial vector. Both warm/cold use same true new puzzle input. At 3× work, final exact union warm2, cold70, dynamic68; highest Q warm2, cold67, dynamic64. No one-draw method is compared as if 3-draw union cost were equal. Dynamic resetting of the single changed given state in addition to ordinary blank-cell resampling **materially reopens** a frozen model that otherwise repeats old solution, preserving z; native cold still exact70 and median2, so no overall efficiency claim. Resetting the changed slot alone was not separately tested, and conflict-local reset alone fails. Gain4 transfers from earlier isomorphic bank without tuning, but not better than deterministic full y reset and weaker than dynamic GAR.

Native model/readout/recurrence bit-identical; no-op controls exact. Same-answer controls remain exact every step on all70 qualified cases even gain4; these controls add logically implied clue from independent solver, not hidden target injection. All raw grids, Q, clue errors, native-matched distances and norms retained, lossless gzip with original SHA. GPU job1488907, H100 def-zhijing, 47s allocation, 29.57s model run. Exact generated bank and source preserved. Original public bank remains benchmark provenance; model weights remote only. 

**Prior art:** [Input-Conditioned Search](https://arxiv.org/html/2610.18547v1) already establishes warm failed-state lock under modified-input hypotheses, and [GAR](https://arxiv.org/html/2610.16427v2) establishes answer-state resampling. This is a distinct *correct prior solution → unique changed target* challenge, with a specific changed-given-slot intervention and observation of severe Q miscalibration under premise edits. Do not claim discovery of generic hysteresis, nor universal revision method. Further practical test should compute shared ambiguous parent once and causally reuse latent state across unique children at fewer total native blocks than cold or decoded-only baselines.
