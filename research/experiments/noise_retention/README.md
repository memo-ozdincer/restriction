# Exact optimizer continuation: can learned computation survive?

Registered before training. The previous noise checkpoint continuation
restarted Adam and erased the exceptional long-range capability. Test
whether this was optimizer discontinuity, stopping noise, or continued
learning itself. Reproduce the exact former 600-update trajectory from
scratch (ordinary first 100, hidden noise thereafter) with original
paired seeds 42–45, then fork weights, Adam moments, step counter and
all random streams bit-for-bit. Four branches: continue noise / remove
noise, each with retained / freshly zeroed optimizer. Fresh optimizer
uses step count 1..200; retained 601..800. No other training changes.
All branches have equal fixed six active and ten padded ticks, 200
updates, 24 boards ×4 rollouts; common prefix computed once per seed.
Evaluate all arms at 600,601,605,620,650,700,800; independent held-out
banks and original fixed bank for historical consistency. Primary
longer and very long 18/32 ticks, native6 competence; record zero-gradient
updates, actual parameter drift, not just optimizer calls. Selected
historical positive seeds are explicitly a mechanistic follow-up,
not a new population estimate. Compare saved prefix to original policy
with a numerical tolerance and report discrepancies; no training if
baseline replay fails structurally. No intervention during eval.

Outcome-driven frozen audit (registered after reading the continuation records): retained optimizer moments moved parameters on most nominally zero-gradient updates; even with retained optimizer the exceptional seed42 deteriorated. Is optimizer momentum alone sufficient to disturb the learned procedure in the absence of any new reward gradient? Independently verify restored checkpoint bytes/fork digest, historical weight equality and every native final checkpoint outcome; then run a diagnostic sequence of 200 zero-valued gradients through the saved Adam moments, never sampling any training tasks or rewards. Compare zero-gradient-first-step observed drift and fresh-long32 performance when applicable. This is a counterfactual optimizer trajectory, not a new learning experiment and not necessarily the observed cause of loss later in actual training.

## Independent frozen audit results

All four replay checkpoints have bitwise-equal float32 weights to the historical hidden-noise artifacts and exactly the historical training win counts. Every one of sixteen fork hashes matches an independently reconstructed digest over weights, moments and RNG states. 300 noise-free saved evaluation panels reloaded and replayed exactly in sample counts; max absolute exact probability difference 1.072e-7. Retained optimizer branches moved parameters on all 200 updates even when only 2–37 had nonzero gradients. At seed42, fixed-retain has 12 nonzero and 188 zero-gradient-moving calls, noise-retain 37/163. Fresh-long32 final exact probability .251/.500/.571/.389 for fixed-reset/fixed-retain/noise-reset/noise-retain from shared .982 initial. Exact continuation therefore does not eliminate fragility.

### Counterfactual Adam-only motion

Starting with the reproduced historical seed42 weights and moments at update600, supply an exactly zero gradient to each subsequent optimizer call. No rollout, reward, or new information used. At fresh-long32:

| Subsequent calls | Seed42 probability | Weight L2 delta |
|---:|---:|---:|
| 1 | .984893 | .005099 |
| 5 | .250261 | .020922 |
| 20 | .250357 | .045100 |
| 50 | .250379 | .051218 |
| 200 | .250380 | .051497 |

Seed43 likewise falls from .497 to .25; seed44 instead rises from .499 to .599; seed45 nearly unchanged at .398. On actual branches with zero first gradient, the frozen one-step predicted score and weight delta agree with observed records. This independently establishes that residual momentum motion alone can destroy (or improve) the extrapolating computation, without a new learning signal and without resetting Adam. It does not establish that later actual loss is exclusively momentum-mediated. The initial optimizer state is deliberately held fixed, so the hypothetical run is a diagnostic of the restored mechanism, not another training trial.

Reproduce via `OPENBLAS_NUM_THREADS=1 python3 audit_frozen.py` in this directory; outputs frozen_audit.json.
