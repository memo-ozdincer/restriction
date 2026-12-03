# Independent check of two deployment claims

On the locked 100-matrix qualification, we regenerated the frozen greedy rollouts and independently replayed every valid candidate and each reported winner on all 256 inputs. Raw tie breaks always used the first proposal. The raw 50-proposal winner matched the archived winner on every matrix. Model-call totals matched exactly.

| Number of neural proposals | Raw winner | Compile only raw winner | Compile each, then choose |
|---|---:|---:|---:|
| 8 | 20.01 | 18.90 | 18.26 |
| 50 | 18.83 | 18.31 | Not measured on locked panel |

With the identical eight proposals, compiling all beats compiling the single raw winner on 42 targets and ties on 58. On separate earlier 100-matrix panels the same eight-proposal improvements were 19.05 to 18.26 on Gold8 and 19.15 to 18.41 on fresh exploratory inputs. Locked eight-compiled versus 50-then-compile gives 24 shorter / 56 tied / 20 longer and averages just 0.05 fewer gates. The neural compute reduction remains large (17,982 vs 111,379 calls). These results support efficient candidate selection and competitive cost at reduced inference. They provide little evidence for a population-level quality gain against the strengthened 50-proposal comparison. Times in selection.json cover this single local warm pass, including forward, independent verification, IPC and rewriting. [Locked replays](selection.json) · [Archived exploratory panels](archived.json) · [Live experiment](../consequence_circuit/README.md).

The 50-proposal raw baseline is the project's algebraic-frame greedy decoder using public AlphaCNOT weights. It is distinct from the authors' original search. The earlier independent reproduction of source-style MCTS on public Gold8 achieved 22.71, versus this stronger portfolio's 18.78; the original paper's precise benchmark number was not reproduced in this comparison. The locked ordinary portfolio time of 11.10s versus 2.17s for eight compiled proposals includes verification. The postprocessed-finalist control also has its own separately measured time. [Prior experiment and baseline definitions](../alphacnot_deep_20261203/larger/RESULTS.md).

The routing projection is admissible for fixed total gate order, identity initial placement, a line, unit adjacent swaps, and free final layout. Erasing every nonretained token maps the full route to a legitimate route on a subset. Each swap contributes to precisely the subsets containing that pair of logical tokens, whose rational weights sum to at most one. The exact small projection can alternatively use unrestricted four-token DP. Hence the 881-fold expansion reduction follows from the weighted projected lower bound; the four-token JIT closure is one way to compute it. We reran the independent Kendall-distance closure and all 20 stored exact path replays. Other hardware graphs or permissive gate schedules require additional analysis. [Exact routing evidence](../consequence_routing/README.md).

All new runs used local CPU at git ed4fba9b with simultaneous unrelated work. The verifier, checkpoint, benchmark and seeds are the same as those in the two source experiments. No training was performed.

## Do strictly longer drafts matter?

Lock the eight-proposal generation on qualification. Of 800 proposals, 786 solved and qualified for compilation. Compiling only the first raw winner uses 100 calls and gives 18.90 gates. Compiling every tied shortest draft uses 149 calls and gives 18.73. Compiling all 786 gives 18.26. On 35/100 targets **every** draft attaining the best compiled cost began strictly longer than the raw minimum. On 19 targets the shortest optimal-to-this-portfolio draft started at least two gates longer, on 11 at least three longer, and on six at least four longer. A raw-plus-one cutoff uses 268 calls and gives 18.49 gates, raw-plus-two uses 403 and gives 18.39, raw-plus-three uses 531 and gives 18.33. Thus raw ties account for only part of the ranking reversal. These cutoffs were measured as diagnostics on the locked endpoint, rather than validated on a subsequent bank. [Every raw and compiled length](ties.json) · [Verified replay](ties.py)

## Can a cheaper compiler identify the two proposals to keep?

A separately prespecified seed 814902 yielded 100 matrices disjoint from all earlier panels. We used eight neural proposals on every matrix and replayed all valid circuits on their complete input truth tables. Four-wire scores ranked the 771 solved raw drafts, then the five-wire pass compiled only the two highest-ranked *original* drafts per target. Every positive five-wire compiler call and all four-wire screening costs were charged.

| Policy | Four-wire calls | Five-wire calls | Mean gates | Targets matching best-of-eight | Measured postprocessing seconds |
|---|---:|---:|---:|---:|---:|
| Two shortest raw | 0 | 200 | 18.87 | 74 | 0.031 |
| Two shortest after four-wire screening | 771 | 200 | 18.64 | 85 | 0.137 |
| Raw length within one gate of shortest | 0 | 271 | 18.68 | 86 | 0.041 |
| All valid | 0 | 771 | 18.46 | 100 | 0.155 |

Screening improves selection at fixed final-pass count, yet consumes almost all the time saved by the 571 avoided final passes. End-to-end warm inference plus processing was 0.709s versus 0.727s compiling all, with an associated quality loss of 0.18 gate. Raw-plus-one was faster at 0.613s. The run measured one shared forward pass and a distinct actual postprocessing pass per policy. Counting each required compiler setup gives 1.214s, 1.226s and 1.112s respectively. Machine load differs from the locked qualification run, so only compare timings within this invocation. [All chosen drafts, costs, timestamps, seeds and outputs](shortlist.json) · [Replay script](shortlist.py)
