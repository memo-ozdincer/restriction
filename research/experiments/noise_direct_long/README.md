# Direct ordinary long-width training versus short-noise extrapolation

## Preregistered question

The selected seed43 five-bit full-addition checkpoint acquired a remarkable
length-generalizing algorithm after 1600 noise .3 updates, without longer
training words. Does ordinary RL readily learn the same capability if
trained directly on longer words, or does terminal whole-word credit
become inaccessible? Test direct training at widths 8/16/32, plus
compute-controlled size curriculum 6→8→12→16→32, all from the same exact
weights/Adam moments. Compare to short-noise training's total actual
forward+backward node-tick budget (three stream-specific budgets from
archived noise30 records), and a preregistered 10× additional budget
for direct32 and curriculum since equal compute implies very few long-word
updates. This asks whether more reasonable ordinary training can catch
up, not whether all possible ordinary algorithms can ever learn.
All train using uniform independent input bits and joint exact terminal
word correctness, no intermediate supervision.

- Direct widths use 2w recurrent ticks (rather than original six), so
  propagation distance is not structurally impossible. At width256
  also evaluate frozen compute at 4w, not just 2w.
- Same 24 independent task groups ×16 proposals/group, same clipping
  and Adam LR .003 with historical optimizer at update2400. Restore
  original RNG stream0; streams1/2 as in previous selected panel.
- Ordinary needs no noise-calibration passes. It computes one forward
  plus one BPTT per update, exactly accounting for each actual node-tick
  (not three unused forwards of the noise experiment). This generously
  allows ordinary more gradient-bearing simulation per compute budget;
  report forward/backward separately, as these are not equal wall cost.
- Stop before overshooting cap. Curriculum five stages allocate one-fifth
  of cumulative cap each; stage transitions may leave a small leftover
  reused in subsequent stage. Compare fixed 32 and curriculum at both
  1× and 10× budget. Direct 8/16 each at 1×. Identical reference cap
  within each stream.
- Direct 256 costs ~101M node-ticks per 24×16 update, larger than the
  entire short-noise cap. First frozen screen per width estimates
  expected successful/mixed groups on a fixed finite independent
  uniform bank, not a population bound. Also coast the original Adam
  moments through the number of prospective 10× direct256 zero-gradient
  updates; inspect reward availability at every checkpoint. If
  estimated total mixed groups across coasting trajectory <.01, skip
  direct256 and report floor. If any qualify, run direct256 at 10× using
  identical estimator (memory microbatch if required). A no-signal
  screen is not evidence that no possible ordinary curriculum can learn.
- Evaluate unassisted exact native five-bit, heldout width8/16/32, and
  frozen 256-bit uniform bank from earlier paper. Record reward counts,
  mixed groups, nonzero gradients, node-ticks, actual attempted words,
  parameter hashes, wall-time, and objective-specific width schedule.

No new training in registration. Source base.py is byte-for-byte the
previous full-addition implementation; independent Python-integer and
ripple arithmetic labels used for wider widths, same semantics.

## Frozen screen (observed before any full training)

128 independent uniform test words per width. Direct256 full-word expected
sampling probability 5.61e-149 at 512 ticks (log10 mean −148.25); 1024
ticks unchanged. No numerical underflow: all 128 probabilities positive
and finite, largest 7.19e-147. Expected mixed group probability 8.98e-148.
Even hypothetical 10× long-budget trajectory of five Adam-only
zero-gradient steps had estimated aggregate 2.16e-146 mixed groups on the
same finite bank; direct256 gate rejects. Width8 43.80% expected exact
(3.439% mixed), width16 10.85% (1.389% mixed), width32 1.28e-6 expected
exact (2.05e-5 mixed). These are finite-bank estimates, not universal
bounds on rare training input structures. In particular width32
previous frozen bank scored markedly higher, indicating heavy-tailed
success probabilities. The actual width32 training trajectories and small
bridging widths are therefore necessary.

Four unit tests passed and a two-update direct8 smoke completed.
No remote training launched by author. Stage README.md, base.py,
checkpoint.npz/json, budgets.json, run.py, test_run.py, audit.py,
sweep.sbatch and optionally frozen screen.json (remote script recomputes).
