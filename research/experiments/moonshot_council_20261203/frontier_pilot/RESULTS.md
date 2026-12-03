# Pure terminal Sudoku learns legal local propagation, not general constraint search

## Actual runs and controls
- Job1478831 completed exit0 on one H100 compute, def-zhijing: allocation40s, script21.69s, peak113MB; both arms paired seed84041, 12,913 unique parameters, four shared learned updates, 1200×48 roots×64 samples=3,686,400 whole-board proposals per arm, all training boards exactly4x4. No solution labels or dynamic legality masks. Full verified reward 1 iff all rows/columns/boxes contain every digit; givens copied as action grammar. Static row/col/box/cell pooling is explicit known task topology, not task-agnostic LLM architecture. This is an RL learning result, not novelty of graph encoding.
- Actual official hard subset: 128 randomly sampled from 20,000 question-only public Sudoku-Extreme-1k test_hard rows, pinned source revision 48941acb15ff8cc57f6fb355dded588ef6c3c2b8. Exact independent MRV search confirms each unique solution; naked+hidden singles solves16/128. Exact solver completes all128 in5.25s on local CPU, mean11,874 and max93,589 DFS calls. All synthetic count/fraction panels singles-solved; separate64 unique6x6 holdout has singles-stalled criterion.
- Job1478834 actual external jgalego/trm-sudoku-extreme@30156fa12589440ab3c89ac2de1472e49335a8aa, 5,029,378 parameters, trained9 supervised; reviewed public source and strict safetensors. All16 published inference steps, no output repair, no clue clamping, no augmentation. 109/128 valid (85.16%), of which93 singles-stalled. Stepwise [29,73,83,87,94,95,98,98,101,102,102,104,105,106,107,109]. 24s H100 allocation,5.56s script. Not a matched training comparator; this calibrates actual benchmark and distinguishes solved standard task vs tiny native transfer.
- Prior art decisive: Nandwani22 [Neural Models for Output-Space Invariance](https://arxiv.org/abs/2202.03229), Table3 supervised BIN train9→12 99.63% and train9→16 27.31%, so generic neural variable-board-size transfer is not new; TRMP [2610.18649](https://arxiv.org/abs/2610.18649) 16k fixed9 99%, PTRM [2605.19943](https://arxiv.org/abs/2605.19943) 98.75% with test stochastic trajectories; AdaC-GRPO [2610.13184](https://arxiv.org/abs/2610.13184) covers curriculum. No method claim.

## Frozen exact evaluation

| Panel | Classical singles | Ordinary 4 / 32 loops | Exposure→native 4 / 32 |
|---|---:|---:|---:|
|Native4 count4–8 blanks (128)|128|128 / 128|128 / 128|
|6x6 same blanks (128)|128|127 / 127|127 / 128|
|6x6 matched fraction (128)|128|94 / 116|98 / 118|
|9x9 same blanks (128)|128|120 / 128|120 / 59|
|9x9 matched fraction (128)|128|4 / 35|5 / 4|
|6x6 singles-stalled (64)|0|0 / 0|0 / 0|
|Actual hard9 (128)|16|0 / 0|0 / 0|

Every raw greedy full board at all32 loops independently scalar-verified, not only summarized ticks; no test-time search or repair. On matched-fraction 9x9 ordinary ever-correct43/128, exposure45/128, but neither solves *any* actual hard9 or stalled6 at *any* loop. Exact classical solver solves them all; such trivial local transfer is not combinatorial search. Primary native qualification passed, road-to-moonshot gate decisively failed. Exposure cull: no substantial advantage, greater late-loop deterioration (easy9 exposure128/128 at8→59/128 at32, ordinary128 throughout8–32).

Ordinary receives2 true reward successes /3072 proposals in first update, so no gradient starvation requiring another intervention. First100 steps ordinary228024 true successes/307200 vs exposure236788 (broader easier input, not same difficulty); last100 ordinary307169 and exposure307149. Both native greedy solved all4,800 training roots in final100. Reward fully saturates and no need scale another set of seeds.

## Raw failure separates local clue validity from global completion

Actual 6x6 stalled row0 (24 blanks, sole solution; classical singles makes3 assignments then stalls; exact MRV search38 nodes):
```
clues     verified solution     ordinary loop32
6.....    642351                634153
.516..    351642                351642
..642.    516423                516425
2...1.    234516                245316
..3.6.    423165                423561
.....4    165234                162134
```
At loop1/4/8/16/32, all predicted blanks have **zero conflicts with original clues** on this row, but predicted blank assignments disagree with one another: 22/17/15/12/12 conflicting blank cells, 24 total. Last grid violates3 rows,1 column,4 boxes (8 groups). Exposure produces exact same final failed grid. This is not absence of known clue legality: coordination across unresolved blanks is missing.

Across all hard9, ordinary final loop only.4% blank cells conflict with known givens versus66.5% blank-blank peer conflict; exposure.9% vs70.1%. Across stalled6 ordinary.4% known-given vs44.5% blank-peer conflict. Individual public row0 (56 blanks; singles alone actually solves it) ordinary retains zero conflicts with clues from first to last loop but unresolved blank-blank conflicts reduce52→42→31→28→25; it never completes. See summary.json for exact raw grids and classical answer only in posthoc analysis. Training never accessed official answers. Learned policy seems to develop elementary native operation and repeatedly reduce peer clashes but not robustly compose it; no mechanism claim beyond these observable outputs.

One weak retention counterexample: exposure easy9 row5 solves at1, fails4, solves8 and16, fails32, introducing duplicate5 in first row while all original clues stay correct. Therefore more recurrent calls cannot substitute for learned globally coordinated constraint reasoning. Ordinary baseline already retains easy ability and defeats exposure arm. This is the same caution from our previous reuse audits.

## Artifacts and next decision
No further compute on this setup. Scope excludes 16x16 because 9x9 serious gate failed. Need genuine search/generalization on hard beyond-singles cases before proposing bigger task. Strong fixed9, supervised and classical baselines make scaling easy toy masks uninteresting. Raw complete training tapes and optimizer-independent final weights retained in remote run directories, exact hashes in scheduler_and_artifact.txt; not uploaded large files. Compact raw result/summary, public subset questions-only provenance, code, and scheduler evidence retained locally. Data regeneration command data.py then extend.py; exact puzzle identities deterministic, timestamp durations vary. 

## Closest-grid census (all 32 frozen readouts, oracle retrospectively)
No new training/selection. Independently solve all64 stalled6 and all128 public9, enumerate closest raw grid in all32 loops (diagnostic, not native inference), compare exact given-legal minimum candidate independently at each blank and same minimum candidate fill after ordinary naked+hidden singles propagation.

| Panel / arm | Mean minimum errors over32 | Roots with ≤1 / ≤2 / ≤4 / ≤8 errors | Mean errors min-given baseline | Mean errors singles then min-fill |
|---|---:|---:|---:|---:|
|stalled6 ordinary|7.02|1 / 3 / 12 / 47 of64|14.47|9.17|
|stalled6 exposure|6.84|0 / 0 / 11 / 53 of64|14.47|9.17|
|public9 ordinary|27.13|1 / 1 / 1 / 2 of128|40.00|31.66|
|public9 exposure|27.05|1 / 1 / 2 / 2 of128|40.00|31.66|

The closest actual beyond-singles case is stalled6 row59, ordinary loop22:
```
clues     verified sole solution   raw frozen loop22
.....1    246531                   246531
...6..    351642                   351632
4.2315    462315                   462315
.1.42.    513426                   513426
62...3    624153                   624153
..5...    135264                   135264
```
Of22 blanks, initial exact given-legal candidate sets have only2 singleton cells, classical singles fills6 then stalls. Independent min-given fill is12 wrong, after-singles min-fill9 wrong; model has **one** wrong blank: r2c5 should4, got3. The same missing4/duplicate3 appears in one row/column/box, no clue conflict. Not a balanced permutation cycle or a hidden globally valid alternate solution. A single correction would solve, but no repair counted. The exposure arm nearest stalled6 row24 at loop14 has3 errors, two reciprocal swaps and one extra duplicated4 rather than2; again the wrong-digit histogram not balanced. No actual complete stalled solution.

Public hardest9 best raw row118 loop7 both arms gets47/48 blanks correct, but ordinary singles fills all48. Sole wrong cell r5c2 should1, got4; duplicate4/missing1 in exactly one row, column, box. This public case is not beyond classical singles. Other public rows largely far from complete (only2/128 within8 errors); most failures are repeated legal-with-givens choices that have not become globally consistent. Learned partial coordination does outperform trivial independent min-fill, but no verified global completion beyond singles. Preserve this narrow near-miss as a behavioural witness, not a capability gain; no further runs.

Complete per-root and witness data closest.json, analysis closest.py. Strong external TRM exact score independently verified against the same givens; all raw failures and successes retained.
