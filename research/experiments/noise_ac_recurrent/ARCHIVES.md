All raw result records, compact weights, exact DP tables and source/checksum
manifests are retained. Extract the corresponding tracked archive in this directory
with `tar -xzf result_dir.tar.gz` then verify its original per-file manifest
`shasum -a 256 -c result_dir.sha256`. Extracted directories remain locally,
not separately committed, to avoid duplicate raw blobs.
