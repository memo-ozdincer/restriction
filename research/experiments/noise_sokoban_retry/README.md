# Native push-Sokoban retry: same experiment, repaired CLI

Second-wave job 2978499 failed Sokoban startup before any training due to
local variable shadowing of banks function. The other 48 records were
successfully recovered; do not rerun. Corrected source in ../noise_sokoban
passes five tests including actual subprocess CLI. Same 12 registered
runs and same parameters, new isolated staging. No new hypothesis;
this is recovery of the original registered comparison.

Job 2978506 accepted on def-zhijing/compute, 192 CPUs, 25 min
requested via CLI override; debug occupied by another research session.
Source a475b32, four remote hashes verified.
Remote /scratch/memoozd/rrl/noise-sokoban-retry-20261130-a475b32.

Completed 2978506 exit0, 84s on tri0013. All 12 training records
retrieved and checksummed. Independent saved-policy replay all 192
panels exactly matched sampled counts, common task bank hashes and
padded recurrent counts; see ../noise_sokoban/audit.json. Runtime
~73s per noise run vs ~59s fixed/logit (noise-generation overhead).
Mean sampled success at common six-tick budget:
same1 fixed/noise/logit 98.9/97.7/98.8%, same2 97.4/96.9/97.0%,
long1 88.5/89.0/87.9%, long2 83.2/82.3/80.9%. At 12 ticks long1
30.3/15.0/52.1%, long2 37.3/26.6/44.9%. At32 ticks long1
33.6/29.8/34.8%, long2 31.7/37.6/31.3%. No consistent
extrapolation advantage despite meaningful baseline competence.
4,096 samples per method across four banks at each tick, four seeds.
