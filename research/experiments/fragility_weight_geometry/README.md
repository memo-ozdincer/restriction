# Frozen weight geometry of acquired arithmetic and corridor algorithms

Registered before audit. Earlier zero-gradient Adam coast erased a
selected corridor capability. Is this fragility generic local
weight sensitivity, or are optimization trajectories unusually harmful
directions? Are multiple success-equivalent noise-trained computations
in compatible weight-space regions? Do small weight moves preserve
native task correctness while destroying extrapolation?

Freeze all 12 full-adder final policies (one selected base seed, 3
continuation streams) and the four original paired corridor fixed/noise
policies. For each, perturb weights isotropically at fractions
1e-4,3e-4,1e-3,3e-3,1e-2,3e-2 of global L2 norm, four paired
directions each with positive and negative signs. Same seed/direction
within architecture. Evaluate native and extended tasks on independent
fixed banks, no training, original verifier. Compare directed line
toward paired ordinary weights for each noise model at same relative
distances (and opposite direction); this direction is not a true
continuation gradient, merely frozen endpoint contrast. Also test
single-block normalized directions at relative global .003, with
same total L2 displacement, and arithmetic mean of all three .3
continuations / pairwise midpoints; no alignment/tuning. Corridor
averaging distinct initializations is not done. Report raw expected
success, greedy/sample counts where applicable, weight displacement,
and native-vs-extended retention difference; no selection by heldout.
No claims of invariant basin volume, global stability or new learning.

## Outcome-motivated directional diagnostic (registered before run)

Generic random perturbations up to 1% global norm left full-adder noise30
near 99.9% whole-word correctness and usually left corridor capabilities
substantially intact, whereas historical seed42 momentum coast changed
weights only ~0.45% and erased long32 performance. Test actual historical
Adam zero-gradient displacement against 16 equal-L2 isotropic directions
and the opposite actual displacement, all on the same evaluation banks.
Use archived exact P,m,v and original Adam; 1,5,20,50 coasting steps.
This isolates whether historical optimization motion is directionally
unusual, not whether all training gradients are harmful. No parameter
selection or new training.

## Frozen compositional weight transport (registered prior to audit)

The high-noise full-adder policies survive averaging across three
continuations and random perturbation. Test functional compatibility
of learned recurrent computation and readout across methods using
same-base checkpoint pairs. Swap complete backbone (self, near, obs,
bias) or readout (sum/carry and biases), and each separate block;
also compare straight-line interpolation at alpha0,.1,...,1 across
paired fixed/noise30 and logit/noise30 policies. Within-condition
noise30 donor/recipient swaps across continuation streams as positive
compatibility control. No alignment or fitting to test labels, no
training. Evaluated clean native5/6 and uniform32/64, same fixed
banks; readout transfer could preserve or destroy computational ability,
but failure alone may reflect interface co-adaptation rather than
incompatible mathematical algorithms.

## Results

Frozen 20 policies on new fixed banks, no training. Noise30 full-adder
uniform width32/64 mean 99.88% exact. Random perturbation to 1% global
weight norm gives 99.88% mean (min 99.86%, 24 signed directions across
3 policies); at3% mean98.38%, min81.14%. Logit learned policies ~90.1%
baseline, ~90.17% at1%, 87.89% at3%. Ordinary near0% long baseline.
The noise-learned full-adder is not generally a hair-trigger basin.
All three pairwise averages and three-way mean of aligned noise30
continuation weights retain ~99.88% long32, 98.6–99.5% native5.
Do not infer cross-initialization mergeability (same base checkpoint).

### Historical Adam direction versus equally sized random directions

Seed42 fresh long32 initial98.23%, zero-gradient Adam5 becomes25.03%,
at only .453% relative L2 movement. 16 matched random directions yield
98.27% mean, min97.91%; opposite actual direction81.55%.
After20/50 steps (.976%/1.108%) actual~25%, random98.31/98.11%.
Other seeds: seed43 loses (.497→.25), seed44 gains (.499→.599),
seed45 essentially unchanged. This is strong directional sensitivity,
not proof the capability sits in a universally tiny weight basin.
On same actual direction first step can improve. Consistent with user
supplied snapshot reproduction where coast creates and destroys
capabilities. Full exact data momentum_direction.json.

### Frozen recurrent core transport

On independent uniform width32/64 (128 inputs per policy), transplant
the full noise30 backbone into paired ordinary readout: expected
99.1–99.2% across streams; reverse (ordinary backbone + noise readout)
near0. Noise30 backbone + logit readout rounds to100.0%, reverse
85.8–92.9%, approximately logit-native. Within high-noise streams whole
backbones and heads swap with ~99.9% success. Single backbone matrix
swaps can destroy performance even among noise streams (co-adaptation);
do not infer universal independent module factorization.

Noise30 ↔ paired logit linear interpolation at alpha .1–.3 toward
logit rounds to100% on these banks, despite L2 distances14.17–14.48.
Toward ordinary (distance4.59–4.79) capability deteriorates sharply:
one stream ~49% already at .1; others drop at~.3. These are frozen
diagnostics, no model choice/tuning based on scores. A larger global
distance can preserve computation better than smaller one; direction
and representation matter. Supports targeted readout-only clean
specialization comparison, which separately uses terminal reward and
matched random coordinate masks. Complete data transport.json.
