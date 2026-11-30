# No-OOD selection: fixed checkpoint portfolio

Registered after the first fixed native-only selectors failed. Instead
of identifying one generalizable checkpoint, preserve uniformly spaced
checkpoints and allocate one ordinary stochastic trajectory to each.
Compare with the same number of independent samples from final weights.
Use fixed indices round(linspace(0,20,k)), k=3,5,21, independent of all
rewards or held-out evaluation. This includes early prefix update100.
Same test ticks per sample, exact primitive terminal verifier, per-board
pass@k = 1 - product(1 - expected complete-path success for each model).
Do not multiply mean probabilities; use joint per-board probabilities
and average after product. Assumes independent action sampling across
attempts; no search or verifier-driven checkpoint selection, but verifier
chooses successful returned attempt. Storage cost increases with k;
does not preserve one general learned policy. Separate base cohorts and
offsets. Evaluation only on frozen long18 and giant32 banks after rule
registered. No new training.
