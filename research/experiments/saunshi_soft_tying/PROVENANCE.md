Source snapshots base.py and base_audit.py copied exactly from
`research/experiments/ut_frontier_pilot/{run.py,audit.py}` (see source.sha256).
Input prefixes source archive `ut_frontier_pilot/results.tar.gz`, extracted
files `results/prefix-static-{42,43,44}-ce.{pt,json}`, hashes in inputs.sha256,
source original results.sha256. No checkpoint copied from another project.
Local input copies ignored; restore the six files into inputs/ from that
tracked prior archive and verify checksums. Output `results.tar.gz` contains
all 24 compact model state dicts and full JSON/log records; restore by
`tar xzf results.tar.gz` then `shasum -a 256 -c results.sha256`.
Replay verifier/model using `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
MKL_NUM_THREADS=1 python3 audit.py`. GPU/cluster unavailable due auth, all
new data generated/consumed locally using shared venv; exact version/hardware
in hardware.txt. Independent replay used system Python3.14/NumPy2.4.2/SciPy.
