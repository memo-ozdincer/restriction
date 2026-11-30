# Dyck-only recovery

Initial job 2981028 startup test failed on a 7.45e-9 float32
cross-host roundoff difference. Corrected test tolerance only,
learner, task, seed, reward unchanged. See ../noise_dyck/README.md
and DECISIONS.md. No training started in original Dyck subjob.
Retry exactly 16 registered runs. Archive original failure in parent.

Job 2981052 accepted def-zhijing/compute, 192 CPUs, 20min;
debug parent still running. Source a48978a, five hashes verified.
Remote /scratch/memoozd/rrl/noise-dyck-retry-20261130-a48978a.

Completed job 2981052 exit0 in 67s, all 16 records retrieved and
checksummed. Independent replay 1,296 panels, all integer counts match,
max cross-host probability difference2.38e-7. Corrected test only;
no scientific changes. See ../noise_dyck/RESULTS.md and replay audit.
