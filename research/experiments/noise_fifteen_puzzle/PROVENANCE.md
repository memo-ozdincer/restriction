# Provenance and scope

- Training source base.py copied verbatim from ../noise_sliding_tile/run.py;
  4×4 native action generator in run.py changes board dimensions, roots,
  horizons and uses the same shared directional recurrence.
- Jobs 2982305 (primary paired training), 2982355 (frozen scaling),
  2982368 (common curriculum qualification), 2982375 (frozen size transfer),
  all under def-zhijing compute, one node each. Source manifests,
  result manifests and Slurm accounting retained.
- bank.json, bank3.json and stress_bank.json frozen before their
  corresponding neural evaluations. solver.cpp is independent classical
  additive pattern-database IDA*, with solver_input.txt, solver_output.txt,
  and stress candidate/output files containing verified solution paths and
  exact cap failures. No solver witness is used as model input or target.
- All trained checkpoints and first hitting times retained in raw JSON.
  Independent Python tuple replay verifies every successful trajectory.
- Stronger comparator audit solves 22/24 original hard roots by one million
  expansions, and 16 stress roots were selected independently of neural
  outputs for failing that capped comparator. No claim of exceeding all
  classical puzzle solvers or a mathematical complexity breakthrough.
