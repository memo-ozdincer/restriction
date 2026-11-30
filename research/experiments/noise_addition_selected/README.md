# Selected learned full-addition checkpoint: noise and extrapolation

## Registered hypothesis (before continuation)

The preceding width1–5 uniform-operand curriculum produced one genuinely
competent ordinary full-word addition model (seed43), 97.19% exact width5
at update2400, while the other three seeds failed the all-four gate.
Question: **once a real multi-output addition procedure is acquired,
does internal-noise continuation improve its computational extrapolation?**
This is a selected-capability mechanistic test, NOT an estimate of the
probability of discovering such a model. Only one historical base seed.

Reconstruct exactly the seed43 prefix with the prior curriculum and
optimizer, checking the recorded parameter+Adam hash at update2400.
Save actual weights, first and second Adam moments, and task/action/noise
RNG states; no fresh optimizer confound. All four treatment arms fork
the same checkpoint. Three paired continuation streams: stream0 resumes
the historical RNG states; streams1/2 use independent fixed suffix
seeds derived deterministically from 43, stream index, RNG role. These
separate stochastic continuation paths, not independent initial
learners. Continue through update4000 on identical width1–5 uniform
inputs, same terminal exact full-word reward, six recurrent ticks.
Arms fixed, noise .1, noise .3, and logit noise calibrated each update
to .3 hidden-noise-induced RMS margin. Identical clean/noisy calibration
compute, task distributions, native architecture, and optimizer schedule.

Primary diagnostic: average clean exact whole-word success on uniform
width8/16/32 at sufficiently large ticks (12/32/64 respectively) and
full tick curves. Native uniform width5 at six ticks is retention
control. Stress balanced carry-lag and all-propagate widths secondary;
per-bit/position and carry accuracy help distinguish partial procedures.
Fixed evaluation banks independent of training and separate from prior
qualification draw; report exact product-of-bit probabilities,
independently sampled/verified word counts, and greedy counts. No noise
or extra mechanism at evaluation. Finite-width training support may
overlap native tests; longer widths strictly outside distribution.
Compare treatments within each continuation stream, not population
significance. If no gain or native collapse, report. No arbitrary
hyperparameter search or replay of other base seeds.

## Exact reconstruction and readiness

Reconstructed the full 2,400-step historical parameter+Adam fork hash
`7832908e00782813abbf9b806eb574913b6940529bb93d42a7b36d4d690dc4ab`
exactly. Saved actual optimizer moments and all three RNG states; checkpoint
hash and source record SHA256 in checkpoint.json. Restoring stream0 and
performing one ordinary update (2401) reproduced every historical stored
weight bit-for-bit. Three additional implementation tests passed for
checkpoint integrity, restored RNG, and paired task/exploration streams.
No treatment run executed yet. Default 1600-update continuation per arm,
12 runs total. Source snapshot: base.py, run.py, make_checkpoint.py,
checkpoint.npz, checkpoint.json, test_run.py, audit.py, README.md,
sweep.sbatch. Checkpoint reconstruction from original seed43 record:
`python make_checkpoint.py --source ../noise_addition_curriculum/qualification/fixed-43.json`.

Submission 2978523, def-zhijing/compute (another session occupied debug),
192 CPUs, 20-minute limit. Source 0532d34, nine staged hashes verified.
Remote /scratch/memoozd/rrl/noise-addition-selected-20261130-0532d34.
