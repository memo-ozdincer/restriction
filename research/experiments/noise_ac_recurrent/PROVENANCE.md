# Operational provenance

All four jobs used Trillium CPU def-zhijing, compute, 192 allocated CPUs,
scipy-stack/2026a, one BLAS thread/process. Isolated remote directory
/scratch/memoozd/rrl/noise-ac-recurrent-20261130. Initial training snapshot
base_commit.txt; source manifests remote_sources.sha256, scale_sources.sha256,
warm_sources.sha256 (includes exact historical MLP .npz snapshots),
warm_scale_sources.sha256. All source hashes locally verified, all four result
manifests verified and compact archives read back member-by-member. Exact
3-tick stationary DP independently replayed using scaling evaluator, all
original and warm H64 endpoints matched to <1e-13. Both cap12 banks exactly
identical in graph, labels and certificates. Original cap11 graph hash matches
archived independently audited original graph/bank. No outstanding jobs.

- 2982301: four prefixes, 12 recurrent continuation endpoints, noisy BPTT
  finite-difference gradient test passed. Padded action/uniform/noise hashes
  match by seed. Every sampled successful training rollout independently
  verified by string reduction. Exact DP on all held-out barriers.
- 2982336: 64 cap11 timing/robustness records, 32 cap12 records, one cap12 bank.
- 2982360: four archived MLP frozen endpoints, 16 continuation endpoints
  (including MLP diagnostic). Exact all-state logits probability equality
  checked before training. Fresh Adam in all 4 branches, no optimizer-state
  reuse claim. Recurrent arms share all random streams; MLP arm has a shorter
  unused Gaussian tensor and identical task/action draws.
- 2982372: 80 cap11 timing/robustness records and 40 cap12 records, same bank.
  Scaling and all warm followups preregistered before respective outcomes.

All frame/tick budgets and terminal verification counts recorded in JSON.
Historical reference bank and MLP checkpoints remain at original tracked paths.
See ARCHIVES.md for raw records/weights. No commit by delegated agent; parent
owns repository milestone and publication.
