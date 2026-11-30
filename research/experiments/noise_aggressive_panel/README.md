# Aggressive hidden-noise follow-up, first wave

User requested immediate experiments and cross-domain tests. The motivating
finding is improved noise-free extrapolation beyond six training ticks.
See ../../INTERNAL_NOISE_RESEARCH_PROGRAM_2026-11-30.md.

First wave has 80 training runs: 44 noise-localization and geometry arms,
16 exact optimizer continuation arms (four shared reconstructed prefixes),
20 binary-carry arithmetic cross-domain arms. All compare unchanged terminal
objective and within-family matched compute. New training addresses specific
mechanisms (internal vs final perturbations, gradient path vs behavior,
noise amplitude/support, retention with or without Adam continuity and
cross-domain carry computation); not redundant seed scaling. Frozen
dynamics audit separate and no training. A Sokoban game pilot is under
development separately; no claim of DRC replication.

Trillium SSH verified tri-login02; def-zhijing valid; no active jobs at
initial check. One 192 CPU debug node, same NumPy/SciPy stack.

Submission job 2978483, def-zhijing/debug, one 192-CPU node,
30-minute limit. Source a30b5bd; all 22 staged files hash verified,
14 local tests passed. Remote /scratch/memoozd/rrl/noise-aggressive-20261130-a30b5bd.
