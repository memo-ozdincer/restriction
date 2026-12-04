# Unrestricted mixed-adder hybrid — time-boxed negative gate

**Decision:** stop this proof sprint; retain existing exact bounded-propagate and homogeneous/periodic claims. The current two proof families do not compose by a simple switch, and extending a finite suffix abstraction to a slanted absolute-position coordinate did not avoid relational wrapping. This is a counterexample to the proposed proof sets/interface, **not** a counterexample to the trained adder's arithmetic.

## Exact necessary switching obstruction

Among original homogeneous wave cases, the only stream/carry panel with *both* 01 and 10 exact wave proofs is stream2/carry0 (five of eight homogeneous cases pass). Exactly check the proposed switch inclusions for each of the two cross-tag directions. Let W_a, B_{a,p} denote the certified homogeneous pre-wave and phase/tail regions. All 54 direct checks fail with strict rational witness (two directions × pre-wave, phases 0..24 and tail repetition):

- Pre-wave F_b(W_b,W_a) ⊄ W_b.
- Phase 0 F_b(W_b,B_{a,0}) ⊄ B_{b,0}.
- Phase p F_b(B_{b,p−1},B_{a,p}) ⊄ B_{b,p}.
- Tail F_b(B_{b,24},B_{a,24}) ⊄ B_{b,24}.

Example: at 01→10 in pre-wave, the directed *upper* enclosure of the true minimal output coordinate 0 is −0.9495945571827586, strictly below the target box's lower endpoint −0.9223398501047194 by >0.02725. The affine extrema over independent boxes are achieved at corners. An inward-oriented tanh enclosure certifies genuine noncontainment, not rounding ambiguity. This alone does not establish a native reachable counterexample.

## Actual exact native witnesses (stronger than corner failures)

Two prespecified width26 mixed-propagate words with source carry0, all-zero hidden initialization and **no disturbance**. At tick24, the last position has not encountered the source signal (position26). Exact rational directed-tanh bounds show the actual state is outside the target tag's previous homogeneous pre-wave box in **both** directions:

| Native operand word | Target pre-wave region | Coordinates provably outside | Largest certified distance beyond that coordinate's box endpoint |
|---|---|---:|---:|
| (01)^25 10 | W_10 | 15/16 | coordinate6, 0.0417285 |
| (10)^25 01 | W_01 | 16/16 | coordinate3, **1.7177755** |

These are finite reachable-state counterexamples to extending the previous homogeneous pre-wave induction even to a single late switch. Note the second large discrepancy: a state can depend strongly on preceding operand-symbol history even though both symbols are semantically identical carry-propagates. This exact witness uses real recurrence and dyadic archived weights; no floating-point numerical inference assumption. The word is not claimed to return a wrong answer. See native-switch.json for exact rational intervals and all witness gaps; replay using native_switch.py.

## New slanted suffix-screen

For each K=2..7 and both streams, enumerate every length-K suffix of operand tags and carry truth (2·4^K modes, four outgoing edges per mode). A 48-tick pre-wave warmup and stationary enlargement were computed using a conservative joined-predecessor interval abstraction. Candidate phase tubes for p=t−j were initialized from finite representative suffix trajectories and enlarged under all suffix graph edges. This is an intentionally incomplete numerical candidate synthesis screen: passing would still need exact native boundary-entry checks and full phase-tail verification; failing negative margins does not constitute a proof of impossibility for other interval or relational abstractions.

All 12 panels wrap every context to almost the entire tanh range before the wave, despite retaining semantic incoming carries. The slanted update cannot recover readout separation from these boxes: by phase4, EVERY mode still has width>1 and fails the correct sign margin in both streams, including K7 (32,768 modes each; 131,072 edges). Worst margins ≈−18.03 and −17.79 respectively. No exact candidate worth checking and no native boundary proof attempted. The decisive obstruction is pre-wave history, not the available number of slanted phase bins. Raw per-tick and phase summaries in screen-*.json. The final tail test would have additionally required F(B24,B24)⊆B24; it is not meaningful for these already failed candidates.

The exact single-switch witnesses suggest putting a specialized switching transient in the automaton; but unrestricted repeated switching carries a history distinct from either old homogeneous family. A finite exact disjunctive/relational language preserving these mixed transients and their reset exits remains an open proof obligation. Do not spend more compute repeating joined suffix enlargements.

## Reproduction/accounting

Local CPU only, no scheduler or GPU, no new model or modified weight, no Paper1 experiment. Run screen.py (NumPy, OPENBLAS_NUM_THREADS=1), interfaces.py, native_switch.py in this folder. Prior source/checker import from paper2_automated_certification_20261203; authenticated original checkpoints and old wave certificate hashes in source.sha256. PLAN.md records initial and post-gate concrete-witness motivations before execution. No extra hypothesis sweeps after registered gate. All new evidence and exact witnesses are compact tracked JSON; no bulk external assets required.
