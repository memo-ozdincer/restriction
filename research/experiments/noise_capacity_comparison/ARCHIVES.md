# Complete raw record archives

The complete raw trained-run records, including all failed tables/models and
weights, are in the tracked results.tar.gz archive(s), with the original
remote results.sha256 manifest and archive.sha256. Raw extracted files are
retained locally and ignored by Git to avoid thousands of bulky JSON blobs.
The frozen tiny results are tracked individually. To reproduce on a fresh
checkout, extract in each directory containing an archive:

```sh
shasum -a 256 -c archive.sha256
tar -xzf results.tar.gz
shasum -a 256 -c results.sha256
```

The archives were independently read back and every member matched its
original remote SHA-256 before publication. No train record is omitted.
