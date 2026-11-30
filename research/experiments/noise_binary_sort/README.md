# Terminal-only learned binary sorting

Registered before any qualification. Distinct from addition, directional
carry or maze propagation: the model sees a distributed collection of
bits and must produce a sorted bit vector with identical multiplicity.
No intermediate target, count, movement plan, desired comparator, or
sorting algorithm is provided. Exact terminal binary reward: all sampled
bits monotone and same count of ones. Native observation raw bit and two
endpoint flags, shared local tanh recurrent operator with separate left
and right neighbor weights, shared output readout per position. Train
uniform random width2–5, six ticks; evaluate fresh size5,8,16,32 and
stress balanced counts/alternating configurations. More ticks are
separate matched inference budgets; output score product exact because
one unique sorted output. This is a learned binary sorting procedure,
not arbitrary comparison-based sorting or sequential swap gameplay.

Hypothesis: internal noise may select a stable distributed computation
that preserves sorted output when run longer, rather than width-specific
lookup or finite-horizon transient. This is a different computation:
global count determines the output boundary, and information moves in
both directions. Qualify ordinary seeds before intervention; all arms
common prefix 1000 updates, total2000, batch24x16, width2–5 uniform,
channels16 Adam .003. Fixed, postactivation noise .1/.3 and approximate
.3-induced Gaussian logit control; identical calibration work and
paired streams. If qualification too weak, record failure instead of
scaling arbitrary hyperparameters. For competence, at least one seed
must achieve >80% exact width5 uniform; full panel only if at least
two qualify, otherwise selected-seed diagnostic requires separate
rationale. Never claim population inference from selected seed.

All four ordinary qualifications passed: exact width5 on 256 inputs
96.8–99.9% (separate 128-input diagnostic 95.2–99.9%); at width8/12
[40.2,82.7,52.9,69.6]%, width16/32 [0.8,21.6,4.4,13.3]%, width32/64
[0,1.6,1.8,0]%. Frozen diagnostic uses same independent banks as
evaluation, no training on them. Full 16-run panel justified. Independent
review: gradient and terminal semantics, pairing, tests correct; logit
calibration pooled RMS not full covariance, binary sort not arbitrary
comparator sorting. Added standalone verifier shape guard (no effect
on legal sampled outputs) and saved-policy final replay.
