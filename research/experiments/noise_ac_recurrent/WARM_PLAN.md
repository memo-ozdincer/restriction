# Follow-up: preserve the competent MLP policy at the recurrent fork

The first recurrent training architecture failed native competence in two of
four prefixes and reached only 0.30% exact heldout nonrepresentative barrier
success under ordinary continuation. Noise raised this to 2.37%, still far
below historical MLP ordinary. The relevant question is therefore whether
noise helps an established competent policy, not whether it rescues a poor
recurrent initialization. Load each historical final ordinary MLP seed
42–45 unchanged, append a zero recurrent matrix; three hidden ticks now
produce exactly the same logits as one MLP pass for every state. Assert
exact frozen policy equality on all cap11 states before intervention. Fresh
Adam for every arm because original optimizer state absent, same exact
weight baseline and random streams, same 900-update continuation, ordinary
vs Gaussian .1/.3 training only, T=3. Include a one-tick ordinary MLP
continuation (matched sampled native steps, not matched internal compute)
to detect consequences of adding trainable recurrence. Same terminal
reward, root bank, seeds, group count, horizon, and primary exact eval.
No gateway labels, no oracle state features, no test-time selection.
This is explicitly a new warm-start experiment, not a matched comparison
to the from-scratch recurrence. Decision: if recurrent architecture
ordinary fails while MLP control retains ability, attribute losses to
architecture/training dynamics and avoid claiming noise gives reliable
mathematical search generalization. If noise beats matched recurrent ordinary
and frozen competent policy, candidate for future harder-domain work.
