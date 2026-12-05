# Launch manifest
Status: queued (not results). Trillium CPU Slurm job **3027713** submitted under def-zhijing, compute partition, 192 CPU node, 15-minute limit; immediate status PENDING. No scientific runtime/output yet.
Remote directory: /scratch/memoozd/rrl/p1-projection-construction-20261205

Recovery:
```sh
ssh trillium-cpu 'bash -l -c "squeue -j 3027713; sacct -j 3027713 --format=JobID,State,ExitCode,Elapsed,NodeList"'
scp trillium-cpu:/scratch/memoozd/rrl/p1-projection-construction-20261205/{pyzx.jsonl,beam-7.jsonl,beam-8.jsonl,slurm-3027713.out} .
python3 summarize.py
```
The batch log prints SHA256 hashes after all arms complete; compare locally before reporting results. If a job fails, preserve log and partial JSONL files separately; no silent selection of partial runs. Expected 96 roots × 6 scoring methods × 3 beam widths = 1728 records and 96 PyZX records. Independent replay verifies every successful construction, and per-arm proposal counts plus wall times are reported. A queue wait is not experiment failure. Candidate cost is exact verified witness length, not a proven global optimum. Source snapshots under src.sha and upstream.sha; root identifiers and baseline seeds immutable.
