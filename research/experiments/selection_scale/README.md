# Screen the expensive neural calls using the known cost of the surrounding circuit

A frozen eight-wire AlphaCNOT can serve as one stage of a larger compiler. On 108 CNOTRL benchmark matrices of width 9, 12 and 15, choosing eight layouts by their outer elimination cost before calling the network gave **32.00 CNOTs** per target. Fifty expensive proposals followed by compiling the raw winner gave **32.66**. Giving the fifty-proposal solver the stronger opportunity to compile its eight shortest drafts gave **31.93** at **81,511 learned steps**, versus **13,631** for the screened solver. On a separate panel of 72 uniformly sampled invertible matrices, the corresponding costs were **50.32**, **51.69** and **49.96**. All methods solved every target. This is a proposal-efficiency result under a fixed implementation. Global minima are unknown. [Registration](PLAN.md) · [Machine-readable results, paired outcomes and timing](screen_summary.json)

## Why the eight-wire recipe needed changing

CNOTRL supplies public matrices through fifteen wires, in three difficulty classes. AlphaCNOT's released identity-mix networks stop at eight. We reduced each target into outer Gaussian elimination gates and an eight-wire residual, then used the same pretrained eight-wire policy as in the earlier experiment. Row and column additions, including pivot repairs, are charged and replayed. Every proposal uses a predetermined algebraic frame, comprising a simultaneous wire relabeling and an optional inverse or transpose. All final circuits return to the original wire names. The scorer optimizes contiguous circuit segments involving at most eight wires with our prior exact five-wire-window compiler. Segments are revisited from both ends while the circuit shrinks. All gates retain unit cost. The actor never sees a larger input than eight wires. This is a verified implementation of a reduction-plus-neural approach inspired by the public CNOTRL notebook. It uses AlphaCNOT weights and records every matrix operation separately. [CNOTRL source and data](https://github.com/RiccardoRomanello/CNOTRL/tree/ca917d0681e4ab8e9c6aece9e1f55a4cd4b2d619) · [Frozen checkpoint](https://github.com/Jaccos01/AlphaCNOT/tree/d7107c5b3aee45b0d807260dca3f27dcb3b9a6a3/trained_models/Card_8/identity-mix)

On development IDs 0–11 of each class, compiling eight drafts before selection improved over compiling their raw winner at every width. The stronger fifty-proposal comparator exposed the limit:

| Width | Eight, compile its raw winner | Eight, compile each | Fifty, compile raw winner | Matched outer reduction + classical PMH residual, eight compiled | Direct full-width PMH, eight compiled |
|---|---:|---:|---:|---:|---:|
| 9 | 16.81 | 16.19 | 16.19 | 16.64 | 17.67 |
| 12 | 32.39 | 31.42 | 30.53 | 32.36 | 36.86 |
| 15 | 53.11 | 52.06 | 50.53 | 53.06 | 71.31 |

All groups contain 36 distinct matrices, 12 per class. On 25 of 108 targets, every best compiled draft among the first eight started strictly longer than the raw shortest. Most of the large advantage over full-width PMH goes away when PMH receives the same outer reduction. This is why the later tests retain the matched PMH control. [Development rollouts](routes.json.gz) · [Matched classical rollouts](matched.json.gz) · [Breakdown by class and raw ties](summary.json)

## Locked screening rule

Compute all 50 possible outer reductions first. The exact number of gates inserted by each reduction is available before the learned residual solver is called. Choose the eight lowest outer counts, resolve ties in proposal order, run those eight neural residuals, optimize every successful complete circuit and keep the shortest. The outer count is an inexpensive proxy; subsequent resynthesis can remove outer gates. An alternative also priced the residual with PMH before selecting the eight. It produced 32.01 on the public panel and 50.61 on the uniform panel. The extra PMH work brought no reliable gain.

| Held-out group | First eight compiled | Screened eight compiled | Fifty, compile raw winner | Fifty, compile eight raw-shortest | Matched PMH, screened eight compiled |
|---|---:|---:|---:|---:|---:|
| Public 9 | 16.31 | 15.92 | 16.39 | 15.69 | 16.47 |
| Public 12 | 32.33 | 30.06 | 30.92 | 30.17 | 30.83 |
| Public 15 | 53.67 | 50.03 | 50.67 | 49.92 | 50.78 |
| Uniform 9 | 24.21 | 23.50 | 23.92 | 23.04 | 24.46 |
| Uniform 12 | 49.29 | 46.21 | 47.46 | 45.88 | 47.00 |
| Uniform 15 | 86.50 | 81.25 | 83.71 | 80.96 | 83.04 |

The 108 public targets use untouched IDs 12–23 in each width and each of Rare, Medium and Overcooked. The uniform panel uses 24 distinct matrices per width, uniformly sampled by rejection from binary matrices and excluding both previous panels. On the public panel, screened eight versus fifty-compile-one gave 30 shorter circuits, 76 ties and two longer. Screened eight versus fifty-compile-eight gave three shorter, 94 ties, 11 longer. On the uniform panel the latter comparison gave one shorter, 57 ties and 14 longer. This is close aggregate quality with an actual loss on some individual targets. All three public Rare cells tied in mean across all four registered neural arms. Public Medium and Overcooked at fifteen wires improved from 69.00 and 85.17 for the first eight to 63.42 and 79.83 for the screened eight. [Public proposals and gate paths](screen.json.gz) · [Strong controls](controls.json.gz) · [Uniform proposals](dense.json.gz) · [Uniform controls](dense_controls.json.gz)

On fifteen-wire public Medium matrix 16, the fifty-proposal bank’s raw winner, frame 29, spent 59 gates on the outer circuit and reached 78 gates in total. Compilation left it at 74. Frame 14 spent 61 gates outside, produced 79 total, and compiled to 68. The cheap screen retained both layouts. The eight-screened solver found 68; scoring only the raw winner of fifty returned 74. Compiling several finalists from the fifty proposals also recovers 68. The ranking reversal and the cheap way of retaining the better draft are different facts.

The width batches used 1.82 warm CPU seconds in total for screened eight on public roots and 3.59 for fifty-compile-one, including generation of all applicable outer reductions, actual neural inference, verifier and compiler. For dense data the corresponding totals were 1.91 and 3.41 seconds. Model initialization, compilation/table setup and module imports are excluded from both timed arms. These single-run timings depend on host load and batching. The call counts include every failed rollout, count logical steps and are independent of timing. The highest-quality top-eight-of-fifty rival reused the recorded fifty neural rollouts, so its extra compiler timing is saved separately rather than treated as a new end-to-end timing. No current-state-of-the-art compiler comparison or instance-level quality guarantee follows.

## Reproduction and inventory

Local Apple CPU, Python 3.11, Qiskit 2.6.2, frozen AlphaCNOT8 checkpoint SHA-256 0941c3a628670052c86153906c75f21bf1f8c65656c64a76a6d1029320d6a082. Discovery checkout 826fecc1d45099ddf2c8180a5bdc59dd64d9431d with unrelated concurrent changes. Pinned CNOTRL and AlphaCNOT revisions are linked above. The data manifests contain per-target hashes, all matrices and exact gate paths. Bernoulli input cases are archived in full. No training or new cluster allocation took place. Preflight reported missing upstream Lean capabilities; this CPU circuit experiment uses its exact binary linear-map verifier.

Use the prior project's AlphaCNOT JAX environment with Qiskit installed, both original repositories at their pinned revisions under /tmp/cnotrl-research and /tmp/alpha-cnot-research, and a C++17 compiler. Run run.py, matched.py, summary.py, screen.py, controls.py, screen.py --dense, controls.py --dense and audit.py from this directory. CNOTRL_ROOT can override the first source path. The compiler source is shared with the prior experiment. Each gate is encoded as n*control+target, acting by XORing the control row into the target row, reducing the matrix to the identity. Reverse gate order realizes the input matrix. Independent Python basis checks replayed all 23,723 stored raw, compiled and control paths across the two screening panels counted by the audit, including repeated paths in separate arms. Since every operation is linear, equality on every basis vector proves equality on every binary input. Numbers are arithmetic means over roots, including the easy inputs.

[Cross-domain decision ledger, including machine-code and tour tests](../../SELECTION_TRANSFER_2026-12-03.md)
