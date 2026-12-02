# Self-directed scratch/read: acquisition failure

The explicit generic read cursor/memory affordance did not solve the original
global-loop orchestration failure. Six endpoints completed, all unqualified
on length1–4. Terminal-label CE fallback also failed. No suffixes launched
under the preregistered rule. Thus no test of this architecture *after*
acquisition; merely giving the generic cursor was insufficient.

2,358 parameters. Expected exact final-symbol accuracy %, exhaustive native
lengths1–4 and held-out lengths at 2n ticks. Held-out sample 96 words, shared
across each mode; all seeds retained.

| Mode | Seed | Native | Primitive greedy | Length6 | Length8 | Length16 | Length32 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Soft RL | 100 | 45.55 | 6/6 | 29.24 | 37.46 | 33.18 | 33.34 |
| Soft RL | 101 | 42.22 | 5/6 | 36.45 | 28.13 | 24.01 | 39.07 |
| Hard RL | 100 | 46.66 | 6/6 | 29.16 | 38.54 | 37.58 | 39.20 |
| Hard RL | 101 | 49.99 | 6/6 | 43.76 | 38.53 | 32.50 | 39.67 |
| Soft CE | 100 | 53.23 | 6/6 | 31.43 | 34.92 | 37.71 | 34.97 |
| Soft CE | 101 | 44.72 | 6/6 | 33.27 | 36.32 | 36.20 | 32.92 |

Order-sensitive same-multiset pairs at length32 / 64 ticks: hard RL
2/96 and11/96; soft RL1/96 and0/96; soft CE3/96 and5/96. No evidence
of learned robust read schedule. In one identical frozen held-out word,
hard100 selected addresses [1,2,6,9,11,12,12,12,12,12,...];
hard101 stayed at address0 throughout first ten loops. Soft controllers
also drift to a narrow address or cycle. These behaviors prove the read
order was not forced, but do not imply a useful learned schedule. All
saved greedy hard read paths available in raw results.

The hypothesis that generic scratch/read access would be sufficient is not
supported at this budget and interface. The old UT CE model's local
competence cannot simply be transplanted to this very different GRU
controller. Need a design preserving existing competence or a stronger
published backbone. No further architecture-shopping or scale-up justified
by these failures alone.

## Verification

Trillium 3000412, def-zhijing compute, tri0188, 192 allocated cores, 41s,
COMPLETED exit0. Remote /scratch/memoozd/rrl/ut-scratch-read-pilot-20261202-01.
Passed three tests (forward/backward gradient test, exact oracle, and matched
hard sampled trajectory). Source and all six output SHA256 verified.

Independent NumPy/SciPy GRU/attention replay checked 96 scored panels.
92 integer scores match; four discrepancies in 64/128-loop endpoints,
at most 2 greedy and 3 order-pair counts. Maximum score probability
difference 2.152pp, confined to long-loop panel. Report PyTorch primary
values unchanged; exact replay discrepancies archived in audit.json.
The numerical instability of some loop trajectories recurs here.
