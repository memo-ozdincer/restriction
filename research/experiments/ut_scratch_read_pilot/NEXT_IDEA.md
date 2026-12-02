# Contingent next experiment: frozen execution primitive, learned orchestration

**Not launched.** The generic scratch/read controller had to learn both
the mathematical operation and how to read memory; no seed qualified.
That is a new *acquisition* bottleneck and not a clean test of reusing the
short-word competence demonstrated by the earlier Global UT.

Instead, freeze the exact previously qualified short-word UT. Give a tiny
learned scheduler generic access to the input memory (choose arbitrary
start/end span or read length, repeated reads/skipping/reordering allowed).
The frozen module applies the selected span to the scheduler's current
predicted symbol; its own output becomes the next visible scratch input.
The scheduler chooses every next request under terminal reward only.
Do not feed verifier intermediate states, prescribe cursor advancement,
force full input coverage or reward correct spans. Terminal reward remains
correct final symbol after a fixed matched request budget.

This is an architectural affordance (explicit module interface and
memory spans), not a pure training-mechanism comparison. It tests whether
the known available competence can become reusable when the agent learns
orchestration *without relearning the executor*. Compare direct frozen
UT, a learned scheduler, arbitrary fixed/random spans and the known
hard-coded short-chunk scheduling upper bound. Count every executor call
and actual node-/pair-ticks. Require equal native task competence before
an extrapolation claim. Same-multiset/different-answer pairs, arbitrary
orders and variable span lengths are crucial anti-shortcut tests. This
does not guarantee success means a general interpreter: the S3 task
admits finite-group shortcuts. If successful, vary operation families
with a preregistered generalization test.

A further control might preserve the original shared representation
instead of making an explicit output-symbol bottleneck; however this
would complicate access to the known qualified executor. Do not launch
until the research question is decided and a precise matched comparison
is registered.
