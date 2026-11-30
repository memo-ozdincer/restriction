# Frozen timing diagnostic (registered after first panel, before execution)

Observed mixed-schedule noise produced only 3/1024 native n5 successes
at six ticks yet 1023/1024 at twelve; small-only noise 768→1023. Ordinary
was stable at 771. Test whether this is a persistent settling effect or
a lucky transient, and whether larger-size success was missed by the
6/12/24 horizon grid. No training and no sampling-based search. On every
saved final checkpoint, unroll noiseless synchronously to tick128,
compute exact n5 Bernoulli policy success probability by enumerating
all accepted graphs (independent exact predicate), and score greedy
graphs at every tick for all eight sizes. Report every success and
first persistent valid tick within finite window. Do not select a
checkpoint or train on timing outputs.
