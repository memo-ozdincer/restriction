# Full-word addition: terminal RL and computation-depth extrapolation

## Registered hypothesis before training

The first exact carry-out experiment found a strong hidden-noise advantage
for 32-bit length despite a six-tick, five-bit training horizon. This
follow-up tests whether the intervention generalizes to a reusable full
addition procedure rather than one binary classification. The learner
outputs all five sum bits AND the carry-out bit at once; it receives only
one binary terminal reward if the entire integer is correct. No individual
bit labels enter the gradient, no partial credit, no demonstration.

Use the same directed local tied tanh recurrence over raw little-endian
operand bits and carry-in as the previous study. The same sum-bit readout
is applied to each operand node, while a separate carry readout applies
to the last node. This is an architectural inductive bias, not a supplied
ripple-carry rule. A word exactly succeeds iff all sampled bits equal the
integer sum, independently checked against Python integer arithmetic.
Training uses identical balanced final carry-lag samples as earlier, on
five-bit operands + carry node; six recurrent ticks per attempt. Evaluation
on width5/8/16/32, fresh random operands, stress balanced carry-lag, and
all-propagate; sweeps at 6/12/18/24/32/48/64 ticks. Native training-size
draws have finite support overlap; longer widths are genuinely outside
training. Full-word exact probability is product of the sampled-bit
probabilities, computed in float64. Per-bit accuracy is diagnostic only.

Arms: ordinary, isotropic post-tanh noise .1/.3, matched Gaussian
action-logit noise calibrated each update to .3 hidden-noise-induced
RMS margin change separately for sum and carry logits (not identical
correlation). All arms execute identical clean/noisy calibration forward
work and paired task/action/noise streams; no noise in evaluation.
Terminal group-centered REINFORCE, Adam. Pilot batch 24 inputs ×16
rollouts, channels16, provisionally 1000 ordinary prefix then 2500
total. Qualify ordinary full-word competence on four seeds before the
treatments, and document any prefix/total adjustment before treatment
execution. If ordinary cannot learn, stop rather than compare failing
interventions. Sufficient reachability at extrapolated inference ticks
does not guarantee correct algorithm learning; both all-word accuracy
and bit accuracy reported. No claim about general mathematical skill.

## Qualification outcome: stop, no treatment runs

All six unit tests pass. The ordinary qualification **failed** across
all four seeds after 1,001 updates (384,384 sampled words/seed). On
128 fixed width-five stress samples, terminal exact success:

| Seed | Whole word exact | Mean per-bit | Greedy word on every input |
|---|---:|---:|---:|
| 42 | 15.596% | 54.424% | 31 |
| 43 | 10.924% | 45.576% | 32 |
| 44 | 15.597% | 54.424% | 31 |
| 45 | 10.920% | 45.576% | 32 |

All four collapse to a constant, frequent answer (31 or 32). The
balanced final carry-lag distribution concentrates mass on uniform
sum patterns; joint terminal reward reinforces those patterns without
learning actual addition. This is a clear failure of this task/trainer
configuration, not an informative post-competence noise contrast. Even
though the learner obtains many rewarded attempts, every seed fails to
solve individual input-dependent arithmetic. This is not reward-starvation
in the strict sense. No intervention was run, no sweep was submitted,
and no claims of general noise benefit/failure in full addition are made.
The four raw compact local qualification records are retained under
qualification/. Exact reproduction: command below (recorded before any
treatment):
```sh
for seed in 42 43 44 45; do
  OPENBLAS_NUM_THREADS=1 python3 run.py --mode fixed --seed "$seed" --out "/tmp/qualification-$seed.json" --updates 1001 --prefix 1000 --eval-n 128
done
```
A future, separately registered question could remove the accidental
output prior by uniform operand sampling or independent task design,
but that changes the task distribution; no such retry authorized or
performed in this qualification.
