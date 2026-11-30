# Hidden-noise follow-up wave 2: established puzzle mechanics and scale

Registered before full training. First wave shows distinct benefit beyond
six trained computation ticks on exact final-carry arithmetic, while
corridor gains are sensitive to noise independence and gradient path.
Test whether this transfers to more established verifiable problem
families, especially real multi-action tasks, rather than repeating
more seeds. 40 training runs plus 20 frozen arithmetic extended sweeps:

- 12 native push-Sokoban runs (small generated 1/2 box layouts, exact
  walking-to-push macro and primitive replay; not public Boxoban/full
  DRC reproduction). Ordinary qualification strong, long-scale headroom.
- 16 native sliding-tile runs (2x3, all 360 feasible states exact;
  ordinary competence 98.5–99.9% on training-distance roots vs 20.9–32.8%
  at greater distance).
- 12 Lights Out runs, exact GF(2) terminal rules. Ordinary only partially
  competent, so larger-board negative would be a floor diagnostic.
- 20 frozen arithmetic policies extended to 64,128,256-bit carry, using
  arbitrary precision independent verifier and new fixed banks; no
  tuning, compare identical inference depth. Source weights are the
  20 results in ../noise_aggressive_panel/results/noise_cross_domain/results;
  staged remotely as policies with exact file checksums.

No action/goal/reward changes within any family. Cross-domain differences
are not a controlled architecture comparison. Native inference and
extended inference results distinct. Exact plans in individual READMEs.

Submission: initial sbatch rejected because another user-session debug
job (2978495) was active; verified it subsequently completed and queue
empty before retry. Job 2978499 accepted on def-zhijing/debug, 192 CPUs,
40-minute limit. Snapshot 5d73108; all 42 staged hashes checked; 15
local unit tests passed. Remote
/scratch/memoozd/rrl/noise-cross-domain-20261130-5d73108.
