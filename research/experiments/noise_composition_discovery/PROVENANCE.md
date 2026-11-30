# Operational provenance

- First source snapshot: /scratch/memoozd/rrl/noise-composition-discovery-20261130; baseline revision base_commit.txt; source hashes matched before submission. Registered README copied back verbatim.
- Second source snapshot: /scratch/memoozd/rrl/noise-second-discovery-20261130; job 2981520; source manifest second_remote_sources.sha256 matched all 12 tracked inputs after retrieval. Second launch used first job's frozen minimax weights.
- Both jobs: def-zhijing, debug, 192 CPUs/node, scipy-stack/2026a, BLAS threads 1. See slurm_accounting.txt; 30 and 26 elapsed seconds.
- All 90 compact run JSONs and remote checksums are tracked. Data are generated from deterministic seed offsets in source, not external datasets. Every label is independently checked during task generation.
- Local frozen native6, shared DAG, game-tree and arithmetic circuit audits: Mac, NumPy 2.4.2. Programs serialize bank/provenance hashes and/or exact board lists. The prior NAND policy source is research/experiments/noise_generalization_panel/results/noise_nand_tree/results, and min/max source is the first-run results here. No new training in those audits.
- No outstanding cluster work from this panel.
