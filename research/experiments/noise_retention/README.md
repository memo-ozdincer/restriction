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
