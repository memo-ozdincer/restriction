# Dyck-only recovery

Initial job 2981028 startup test failed on a 7.45e-9 float32
cross-host roundoff difference. Corrected test tolerance only,
learner, task, seed, reward unchanged. See ../noise_dyck/README.md
and DECISIONS.md. No training started in original Dyck subjob.
Retry exactly 16 registered runs. Archive original failure in parent.
