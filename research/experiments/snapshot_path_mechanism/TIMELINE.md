# Acquisition of the portable mark over training

Pre-registered before retrieving the new snapshot-reproduction runs.
The causal pulse audit with historical checkpoints found that one
exceptional same-reuse policy learned a near rank-one large-amplitude
goal-associated mark, and local recurrence regenerates that mark only
above a natural-state-support threshold. We do not yet know whether
the code emerges discontinuously, is common but transient, or only
occurs once. The new snapshot assignment panel independently stores
all 25-update checkpoints from 100 to 600. Audit each capture without
training or checkpoint selection. Include all assignment modes/seeds
and select-stream offsets, noting that offsets share initialization.

Two independent small banks (32 donor and 32 recipient depth2 boards,
edge length4–6, seeds 88121/88122). For each stored weight capture:
- Native exact full probability at 18 ticks on independent recipient
  boards (not just root). Compare archived fixed-bank long18 score;
  neither bank used in training.
- Source and recipient cut-state differences from exact no-goal
  trajectory at 12 and 18 ticks; report norms, fraction >=4, root
  probability, target-vs-opposite-goal output difference.
- Estimate the normalized mean direction from independent nonzero
  donor deltas (threshold1e-4) at tick18. Report unsigned rank-one
  energy and signed cosine coherence. Do not infer a useful code
  from normalized tiny deltas.
- Probe clipped natural-range interior pulse at doses .5/3/4/5.8,
  at correct-side and opposite-side recipient cut vertex, then
  remove goal marker and continue 12 ticks. Equal-absolute-dose
  isotropic control at5.8. Report baseline no-pulse, realized norm,
  probability, signed margins and goal-side difference.
- Compare native and transplanted signal strength across optimization
  time; characterize observed onset/decay (do not claim causal ordering
  finer than 25 updates). Outlier mark threshold operationally defined
  before result inspection as cut native mean norm >=3 and clipped
  5.8-dose correct-minus-opposite probability >=.5. This is a
  descriptive threshold, not reward, training selection or an
  algorithm definition. Record all captures (not only high performance).

All scripts frozen evaluation, no parameters or optimizer updates.
Compare source-checkpoint hash and independent archived weights
shape; equal inference computations only for corresponding diagnostic
arm. Some controls may lack any measurable donor delta, record that
rather than injecting arbitrary direction. Exact root/route
verification reuses the previous diagnostic functions.

## Outcome-motivated broad pulse timing diagnostic

Initial timeline: 40 captures from 24 trajectories score >=90% on the
fresh long18 bank, yet only same-42 update600 passes the prespecified
clipped-mean-pulse signature. This could merely reflect our fixed pulse
dose or +12 readout phase. Before running followup, retain **all** those
40 captures and test actual native recipient-specific cut-state deltas
(in-range by construction) at all additional ticks 1..32 on a third
64-board independently seeded depth2 long bank (88125). Opposite-side
pulse clipped to tanh range and no-pulse controls; plus retain entire
native true-goal hidden state but turn goal marker off, contrasted
with continued true-goal input, across all added ticks. The goal-off
conditions diagnose persistence rather than solve a native task. Compare
max, median, and fraction of 6..32 ticks >=90% root probability, and
correct-minus-opposite pulse separation. Report actual tick curves.
High-readout captures are selected on prior evidence; this is a
mechanism study, not a population comparison. Does autonomous mobile
signal persist broadly, or was it unique to the exceptional historical
snapshot seed? No training or optimized intervention.

## Results (71 trajectories, 1,491 frozen captures)

All captured parameter hashes match. All exact independent recipient
scores are computed by native inference with independent primitive
route verification. Eight distinct initialization seeds in each base
mode; seed42 offset variants excluded from this table because they
share initialization.

| Assignment | Ever >=.90 on fresh long18 | Final >=.90 | Mean best | Mean final |
|---|---:|---:|---:|---:|
| Fixed | 0/8 | 0/8 | .462 | .401 |
| Independent noise | 2/8 | 1/8 | .621 | .469 |
| Permute without reuse | 1/8 | 1/8 | .613 | .535 |
| Same reuse | 2/8 | 1/8 | .628 | .555 |
| Root-only | 2/8 | 0/8 | .628 | .510 |
| Late-only | 2/8 | 0/8 | .604 | .525 |
| All-shared | 1/8 | 0/8 | .614 | .518 |

Best scores are explanatory diagnostics, not final treatment effect.
On the 32-board independent bank, 40 captures across 24 trajectories
(includes same-initialization offset variants) achieved >=.90 exact full
long18. The operational marker signature occurs only once: same-42
at 600. Even same-42 had recurrent temporary native activation at
175/300/350/550, then disappearance. It was .753 at550, .501 at575,
.999 at600. Independent42 .967 at400→.280 at425, .985 at550→.243
at575; thus independent noise can discover high performance without
snapshot reuse and lose it soon after. Other final high solvers can have
native cut norm >6 but clipped mean pulse separation near zero
(e.g. root-only42-offset3 .9994, norm6.541, separation~0).

Broad timing audit across all 40 captures, actual native in-range
single-cut pulses and opposite-side clipped transfer on fresh
64-board bank, 1..32 added ticks: only same42@600 has max directed
pulse separation>=.5 (actual .78). Highest other .1093. This is
not just phase or artificial pulse-dose mismatch. Nevertheless
26/40 maintain >=.90 median first-branch correctness when preserving
their entire goal-conditioned hidden state and turning goal input
off. They are not merely relying on sustained external goal
forcing. The exceptional policy's representation is distinctive:
a portable local mark sufficient to regenerate useful spatial
computation, whereas other high performers may require distributed
state, different timing, or different local representation.

Full data: timeline.json, high_capture_pulse.json. No training.
