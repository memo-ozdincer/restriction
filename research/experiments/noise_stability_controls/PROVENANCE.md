# Provenance and restoration

Tracked source snapshots, exact manifests and archived complete records.
All three jobs completed exit0, def-zhijing/compute, 192-core CPU nodes:
2982134 (six local relative-scale arms), 2982141 (two full trajectory
relative-scale arms), 2982144 (eight nonzero-floor arms, registered after
observing a zero calibration gradient but before retrieving endpoint results).
19 qualified prior forks identified in qualified_manifest.json; the
prior raw records can be extracted from noise_competent_fork/results.tar.gz.
Source baseline and fork scripts are byte-identical archived snapshots.
All remote source manifests checked on upload. Existing prior seed
weights and Adam hash independently reconstructed, all archived prefix
counts and weights exact; all new suffixes match archived ordinary
task, noise and sampled-action stream hashes, budgets, and all held-out
bank identities. Finite-difference auxiliary-gradient tests pass.
Every artifact was retrieved and verified against remote SHA-256,
then compressed into explicit Git-tracked archives whose members were
read back and compared against the original SHA-256 manifest.

Restore and regenerate analysis:
```sh
for d in results trajectory_results floor_results;do
 shasum -a 256 -c "$d.archive.sha256"
 tar -xzf "$d.tar.gz"
 shasum -a 256 -c "$d.sha256"
done
# Restore prior competent-fork archive if its results were not extracted.
python analyze.py
```

The summary interpretation paragraph was appended after generation.
No source or result files from another concurrent experiment were modified.
