# Internal noise localization and geometry

Registered prior to smoke/training. Original six-tick terminal-only recurrent
corridor learner: internal noise .1 improved clean 18-tick extrapolation, not
native six-tick competence. Is this caused by perturbing intermediate
computation or merely changing external action sampling? Does leaving the
tanh range contribute? Does input perturbation instead of output perturbation
have the same effect? Does dose and within-task shared noise matter?

All arms same exact base learner through 100-update common fork, then
600 total updates; four paired seeds 42–45. No process rewards, model
architecture or environment changes; same original task/action streams,
terminal replay verifier, optimizer. Each decision performs two ten-padded
tick forwards (one clean reference and one treatment forward), one BPTT;
identical active and padded recurrent forward/backward count across arms.
Clean reference is redundant in every arm except matched-logit gradient control.
Intervention arms:

- fixed (baseline)
- all (original post-tanh sigma=.1 at all active ticks; original code)
- early (post noise ticks 1–5 only, sigma=.1)
- final (post noise at tick 6 only, sigma=.1)
- final-dose (tick6 only sigma=.1*sqrt(6); equal total nominal independent variance, not induced variance)
- clipped (post .1 then clip to [-1,1], correct gradient mask)
- pre (add .1 to preactivation before tanh)
- low (.03 post noise)
- high (.3 post noise)
- shared (post .1, identical draw across four rollouts of each task)
- matched (sample exactly from original all-noise probabilities, but use clean-state
  BPTT/readout gradient; noisy softmax with clean Jacobian is a precise
  behavior-matched, straight-through/noisy-logit surrogate at current weights.
  Not equivalent to ordinary policy gradients; training trajectories diverge
  after weights differ. At identical weights and RNG, action probabilities
  are exactly equal to 'all'. The intervention isolates the gradient path
  instead of conflating behavior with additive-noise scale guesses.)

'All' retains original random draws through padded inactive ticks for exact
reproduction, and variants generate draws at every padded tick too. The
redundant reference forward is RNG-free. Dose measures nominal amplitudes,
not effective signal-to-noise through nonlinear recurrence. No additional
output perturbation in evaluation.

Primary distinction: mean clean exact success on longer/deeper independent
banks at ticks 6/12/18; measure longer tick curves 3/6/9/12/18/24/32/48 on
same and longer scale and additional long/deeper/giant scales. Report
sustained performance over 12–48 rather than selecting best ticks. Original
long bank exceeds native local receptive field; only long-tick diagnostic.
No claim that an improved score alone proves a novel algorithm.
