# Dyck-1 language recognition: iterative counter generalization

Preregistered before qualification. Does hidden-state noise teach a general
counter-and-invalid-prefix computation, rather than a short-window classifier?
This is a formal-language recognition task, not carry-out arithmetic. All
examples contain equal numbers of opening and closing parentheses, so total
symbol counts never distinguish positive from negative. An accepting string
must never have a negative prefix balance. Native verifier checks the whole
string. Training uses only sampled binary accept/reject correctness reward,
group-centered REINFORCE, no intermediate counts, state or label supervision.
The architecture shares a local directed recurrent map across token positions,
with a single final-node accept bit. No length, balance, or handcrafted prefix
feature is provided. Train lengths 2,4,6, fixed seven recurrent ticks (enough
to see entire string including start boundary). All modes same task/optimizer/
init/action stream. Ordinary prefix qualification before paired continuation
(noise .10/.30 and Gaussian logit noise calibrated to .30 induced output RMS).
Evaluation perturbations removed, exact class-balanced acceptance probability
on unseen lengths 8,12,16,32,64 and matched 7/length+1/2length+2/4length+4
compute budgets. Short training bank finite and may overlap evaluation, so
only longer lengths count as OOD. Positive examples sampled uniformly from
all Dyck paths by exact integer completion counts; negative examples uniform
from equal-count paths conditional on invalid. Also evaluate deeply nested
positive and single-prefix-invalid negative families. Replaying verifier via
stack independently. Held-out classes remain binary, exact terminal reward.
Noise advantage at matched long inference ticks supports recurrent algorithm
generalization, not native competence; counter validity is not established
merely by a lucky short length or guessing uniformly. If ordinary training
cannot learn meaningful native performance, stop before substantial treatment
compute and record failure.

Qualification correction (before new execution): all four original ordinary
seeds converged to identical 85.1% length6 accuracy and 88.25% length4
accuracy, consistent with reading the final symbol (positive necessarily
ends close). This is not compelling evidence of computation. Preserve
original implementation initial.py and qualification data. A new
distribution holds BOTH endpoint symbols identical across classes;
negative examples also begin open and end close. There are no eligible
negative examples at lengths2/4; hence train on 6/8/10, fixed 11 ticks,
and evaluate 12/16/32/64. All other settings hold. Prospective native
qualification 2500 updates, four seeds; threshold >=80% on all native
lengths on at least three seeds, otherwise stop. This is a new benchmark
formulation, not an improvement to historical intervention. Uniform
positive and conditional-negative draws still used. Deep stress pair
has final close and first open both classes; negative has an interior
invalid prefix and restores the total to zero. Terminal reward unchanged.

## Corrected qualification complete / final panel

All four ordinary runs completed at 2500 updates. Native length10 exact
accuracy seeds42–45 was 82.81/91.74/82.81/76.56%; three seeds satisfy
the preregistered >=80% criterion for each width6/8/10. Qualification
is imperfect: the best balanced-class suffix-only classifier on length10
gets 82.74% from last four symbols, 91.07% from last five. Seed43
greedy 121/128 at native width10, but extra compute reduces its width10
accuracy to 32.6% at22 ticks. Frozen width64 exact at130 ticks is
68.7/52.0/68.7/64.8%, leaving headroom. Thus the panel is a useful
test of native success without assuming learned general counter.
Keep all four seeds (including weaker45), same prefix2500 to total4000,
four arms fixed/noise .1/noise .3/logit calibrated to .3. No noise
training prior to qualification. Same fresh task/action/noise streams
and node-tick counts.

Additional outcome-motivated test bank: matched prefix pairs, with one
valid and one invalid balanced length6 prefix, then exactly identical
random valid Dyck suffix. Entire suffix cannot distinguish classes.
Primary extrapolation diagnostic thus includes class-balanced regular
width tests and this same-suffix stress, separating count/invalid memory
from suffix shortcuts. Deep stress is a repeated deterministic pair
and not an independent sample count. All 5 tests (generator/verifier,
Catalan counts, matched causal prefix, gradient finite difference,
paired compute/streams) and actual short CLI passed. Stage README.md,
run.py,test_run.py,audit.py,sweep.sbatch; initial.py and qualification/
qualification2/ are local provenance, not needed at runtime.

### Trillium unit-test recovery

The first remote invocation failed before training in test_prefix_pairs:
the causally identical final-node logits differed by at most 7.45e-9
(float32 BLAS/SIMD evaluation order). The input suffix equality remains
bitwise checked. Change only the logits test from exact array equality
to a tight explicit tolerance (absolute 1e-8, relative 1e-7), consistent
with the reported roundoff. No learner, reward, generator, verifier,
budget, seeds or evaluation changed. The original remote attempt is not
a training run. Local five-test and actual CLI smoke rerun after fix.
