# Fixed-budget 2048-bit extrapolation (prespecified frozen follow-up)

The main paired pilot found that the exact published checkpoint first got
all 32 official 512-bit examples correct at tick218, ordinary continuation
at191, and noise continuation at169. On four fresh 1024-bit inputs the
corresponding first all-correct ticks were425,377,301. All three eventually
solve every tested case. Thus the observed gap is primarily computation
speed, not accuracy at their generous final horizons.

**Hypothesis:** that speed gain translates into materially more exact
whole-word successes under the same fixed 500-loop inference budget
on fresh 2048-bit inputs, twice the prior width. If all arms fail, the
noise gain does not extend this far at the fixed budget. If all solve,
the budget is not discriminative. This is a decision-relevant extrapolation
boundary, not added seed replication. No new training/checkpoint selection
or choice of horizon from the new outputs.

Evaluation: all three frozen/clean/noise weights from job3000434,
eight independent 2048-bit Bernoulli inputs (original thresholded-uniform
generator semantics, Torch generator seed992048), original prefix XOR
targets, shared exact bank (no OOD use in training). Run exactly500 loops,
clean inference, compare fixed tick500 whole-word exact counts and
incorrect output bit counts. Preserve all per-case and per-tick records
as in original evaluator. N8 pilot; no population or asymptotic claim.
