# Provenance and restoration

- Trillium CPU job 2981938, account def-zhijing, compute, 192 CPUs,
  source snapshot /scratch/memoozd/rrl/noise-competent-fork-20261130.
  COMPLETED 52 seconds (Slurm accounting), exit 0.
- Local and staged source hashes matched before launch. baseline.py is an
  exact copy of noise_finite_operation_tables/run.py. panel.json includes
  the upstream table_summary.json SHA-256 and frozen ridge coefficients.
- Unit tests verify primitive table ordering, rollout readout agreement
  with baseline forward, and paired branch task/draw hashes.
- analyze.py audits all 72 results, qualification criterion, branch
  task/draw/compute pairing, input banks, and frozen primitive/native
  identity. results.sha256 is the cluster-generated manifest.
- All 72 raw records, including failed prefixes, weights, and every
  registered/extended depth/class/settling and clamp result, are tracked in
  results.tar.gz. Each archive member was independently rehashed against
  results.sha256. The extracted local results directory is retained, but
  ignored to avoid two copies in Git. To restore:

```sh
shasum -a 256 -c archive.sha256
tar -xzf results.tar.gz
shasum -a 256 -c results.sha256
python3 analyze.py
```

All numeric results are descriptive of this panel. In particular,
the predictor is trained on data from a different earlier continuation
horizon, and only qualified checkpoints receive continuation outcomes.
