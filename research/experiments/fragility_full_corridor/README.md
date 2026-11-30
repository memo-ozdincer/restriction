# Direct long-corridor learning versus emergent extrapolation: fragility comparison

## Registered hypothesis

The prior six-tick hidden-noise corridor result produced long-path capability
that could be erased by residual Adam motion alone. User asks whether
ordinary RL trained over the full problem distribution would learn a
different, less fragile computation. The concurrently registered
`noise_direct_long` tests this question for full addition; this independent
test instead uses the branching-corridor environment (random success ~25%
at any path length, so terminal reward is not fundamentally inaccessible).
No hidden-state supervision, no additional reward, no oracle at training.

From each of four exact ordinary update100 forks (seeds42–45), reproduce
ordinary/noise short training and compare direct long and full-length
training using original terminal REINFORCE, optimizer and architecture.

- short-fixed: original length1–2, six active/ten padded ticks, 500 updates.
- short-noise: exactly original hidden post-tanh noise .1, same task/ticks/steps.
- long-budget: all edges length4–6, ordinary 18 ticks, same recurrent compute
  cap as paired short-noise training (actual padded nodes × ticks × proposals
  × decisions × forward/backward, no dummy extra compute).
- full-budget: ordinary length1–6 uniformly per edge, 18 ticks, same cap.
- long-attempts: direct long with same 500 updates/attempts as short arms,
  deliberately higher compute. Distinguishes no-signal versus insufficient
  gradient-bearing updates. Cap-matched arms stop before exceeding cap;
  matched compute is within one batch, not exact. Record all raw counts,
  including active/padded graph ticks, attempts, and primitive moves;
  forward/backward node-ticks separately, not assumed wall-time equivalents.

All conditions retain pristine update100 model+Adam+RNG fork. For each seed,
derive actual short cap by using a cloned task RNG to enumerate 500 original
short batches (no gradients); no reward observations or test data used.
Each phase has new separate fixed heldout banks. Primary direct learning
outcome: fixed 18-tick fresh long and 32-tick giant corridors (edge7–9),
six-tick fresh short performance separately. Additional fresh deeper
geometry and 64-tick sweep distinguish stable extrapolation. Save endpoint
weights and optimizer snapshots. Record weight-block norms/spectral radius
and original input-class goal sensitivity vs distance (diagnostic only).

Then fork each endpoint three ways: 100 ordinary short-training updates
with retained Adam, same with reset Adam, and 100 gradient-free Adam
coast calls with retained moments (diagnostic only, no new samples).
Actual ordinary branches use identical new paired task/action streams
across all endpoints so task distribution/gradient estimator is not
changed; optimizer step counters handled correctly (reset starts at 1).
Measure exact probability at updates0,1,5,20,100 and L2 drift, optimizer
moment magnitudes, nonzero/zero-moving updates. Frozen isotropic parameter
perturbations ± four unit directions with absolute L2 .02/.05 (chosen
from historical observed momentum displacement .0209/.0515) on long
and native banks separate geometric sensitivity from optimizer direction.
No intervention during evaluation. Compare fragility primarily among
endpoints with independently verified fresh long18 ≥80% AND short6 ≥90%;
threshold is prespecified for interpretation only, never used to train or
pick checkpoints. Report every endpoint including nonqualifiers. If none
qualify, no conclusion on performance-matched stability. No inference
that a finite seed panel establishes universal algorithmic robustness.

The meaningful win would be a short-noise model acquiring strong
zero-shot giant-depth computation at matched budget while direct long
learners specialize, OR a directly trained long solver maintaining the
same extrapolating capability under ordinary short updates/momentum,
suggesting robust objectives rather than noise-dependent dynamics.
This is a new domain/fragility question relative to direct-long arithmetic.
No additional seeds to improve significance. Source corridor.py copied
byte-for-byte from original. Local tests and smoke only; no remote
submission by this author.

Four unit tests passed, including bit-for-bit original short training
gradients/verification counts/RNG, graph compute accounting, every
leaf primitive replay, and zero-moment coast equivalence. Five-arm CLI
smoke with shortened prefix/training and probe parameters completed;
independent endpoint and branch evaluation replay audit passed. Smoke
cap controls stop with coarse ratio due to tiny budget; full 500-step
cap leaves at most one long/full batch unused. Source hashes archived.
Frozen perturbation reference is evaluated on exactly the same first
32 boards as perturbed models.
