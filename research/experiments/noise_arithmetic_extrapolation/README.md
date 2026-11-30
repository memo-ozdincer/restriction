# Frozen arithmetic extrapolation beyond 32 bits

Registered before running. The first-wave 0.30-noise models score 99.5%
on balanced 32-bit carry at 48 ticks versus ordinary 75.5%, 88.0% on
full-width propagation at 64 ticks versus 61.6%. Question: did the
intervention produce a recurrent algorithm that persists to much longer
arithmetic chains, or only a finite length gain? Freeze all five arms/four
seeds, no selected model. Generate fresh balanced and full-propagation
banks at widths 64,128,256; validate via Python arbitrary-precision
integers plus scalar ripple arithmetic. Output final carry, not full sum.
Probe at exactly width+1, 2width and 4width+4 ticks, plus original six
ticks as structural floor. Fixed same inference budgets across arms.
Print exact expected accuracy and sampled/greedy counts, no oracle
selecting best ticks. 128 independent examples per split; same across arms.
No new training. Source policies from first-wave checksummed artifacts.

## Frozen carry mechanism audit (registered before running)

The strong 256-bit noise30 performance motivates a distinction between
length extrapolation caused by stable carry transmission versus incidental
input-correlated guessing. No new training or readout fitting. Use all
twenty policies. On matched 64-column pairs with identical randomly
chosen complementary bits (propagate columns), alter exactly the source
of carry: boundary input at cell0, or generate/kill column at cell17,
with common preceding prefix. Evaluate each cell's *existing* native
action head as an intermediate carry diagnostic, never as supervision.
Track per-distance paired correctness, signed margin, hidden-state
separation, first durable correctness (all subsequent observed ticks),
and propagation-wave speed through 256 ticks. A first-durable time is
censored if the pair cannot be correctly distinguished by the final tick.
Compare continuous source input to a single transient source-cell latent
copy at tick6, and norm-matched random impulse; latter two subsequently
receive identical base inputs. Hypothesis: high-noise training yields
faster, more durable task-relevant transmission, particularly internally
generated carry. Matched pulse tests distinguish self-maintaining latent
signals from continuously driven fronts. Causal locality implies a source
change cannot affect a downstream cell before graph distance permits.
All labels obtained by exact scalar ripple and separate Python integer
prefix arithmetic. Numerical scale caveat: native logit magnitude not
independently calibrated across arms; use correct sign as primary.

Outcome-driven additional diagnostic (before run): noise30 all seeds
transmit internal generate/kill signals, but coherent carry propagation
requires also correctly *overwriting* earlier carries. Test width64
paired inputs with first opposite generation at17 and a shared reset
at33 (alternating common 00 or11 by pair), all other columns propagate.
The opposite signal should remain discriminable between sources and
cease after the shared reset; downstream logits should correctly report
the second reset value regardless of the first. This distinguishes
a functioning carry algorithm from a simplistic longest-range signal
transmitter. Report all native intermediate outputs and hidden/margin
differences before/after reset, zero supervision.

### Mechanism results

Internally generated carry: opposite generate/kill columns at cell17,
47 propagation cells to output. Median first durable correct terminal
tick (both members correct for every remaining tick; `>256` censored):

| Arm | Seed42 | Seed43 | Seed44 | Seed45 |
|---|---:|---:|---:|---:|
| fixed |154|>256|94 (53.1% durable)|>256|
| noise03 |142|153|96.5|>256|
| noise10 |137|>256|65|134|
| noise30 |48|66|50.5|71.5|
| logit |173|>256|109|>256|

All 128 generated matched pairs across noise30 seeds distinguish both
signs at the final cell through tick256, and the existing native readout
is correctly oriented on *every intermediate suffix cell* at that tick.
The fastest model reaches the causal lower bound tick48. This directly
establishes improved recurrent transmission speed and reliability within
the tested family rather than just higher final score. It is not a proof
of arbitrary-length addition or worst-case correctness.

Boundary carry-in reveals an independent defect: seed42 noise30 fails
all 32 pairs, seed45 only 59.4% durable, other two noise30 seeds all pairs
durable (median93/68). Seed42 boundary hidden pair difference decays
from2.19 at source to3.5e-5 at distance8, while internally generated
hidden signal stays 5.43 at distance47. Thus the dominant defect for one
otherwise strong learner is boundary encoding, not its carry recurrence.
Single-source goal-derived pulse at tick6 does not robustly transmit
through noise30 (pulse terminal margin 0/.498/4.10/~0 vs sustained
14.32/15.92/16.38/15.85); high noise appears to learn continuously driven
carry propagation, not necessarily one-shot latent memory.

Shared reset at cell33: all noise30 native intermediate signs between
sources correct by tick32. At tick48, both-pair final correctness is
99.2% noise30, 52.3% fixed, 50.8% logit; at tick256, 97.7/86.7/87.5%.
Three noise30 seeds have exactly zero residual old-sign margin at final
cell after shared reset, fourth retains leakage (mean abs1.54, both
correct on90.6% of pairs at256), demonstrating some late computation
fragility. Noise03 asymptotically achieves full correctness on this
shorter two-source split, but much more slowly (50.8% pairs both correct
at48, 84.4% at96,100% at256). These are paired diagnostic data, not
additional training or independent population estimates.

Reproduce with `OPENBLAS_NUM_THREADS=1 python3 mechanism.py` then
`OPENBLAS_NUM_THREADS=1 python3 reset_mechanism.py`.
