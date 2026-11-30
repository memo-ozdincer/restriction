## Frozen horizon and solver-difficulty follow-up, registered before training outcomes
Test every saved policy with no extra training, hidden noise disabled.
Compare inner recurrent ticks 3/6/12/24 and action horizons 16/32/64/80/160/320.
Exactly 16 fresh trajectories per root per tick condition, same action uniform
draws and starting roots across policies; trajectories reused for every horizon.
Report correctness by shallow exact distance, medium/hard Manhattan lower bound,
and capped PDB solver outcome. All wins independently replayed.
The stronger PDB audit found 22 of the 24 original hard roots solvable
within a million expansions, so that bank is not convincingly difficult
for standard classical search. Add a predeclared stress bank of the first
16 unique 64–100-step nonbacktracking scrambles (seed 171911,
Manhattan lower bound ≥26) failing the same additive PDB 1m-expansion cap.
Use at most 512 candidates; if fewer than 16 qualify report all qualifying.
Do not use any model outcome in selection. These stress cases are feasible
within ≤100 actions, but may not fit the earlier horizon80; primary stress
evaluation is horizon160/320. No claim of failure of all modern exact solvers.
