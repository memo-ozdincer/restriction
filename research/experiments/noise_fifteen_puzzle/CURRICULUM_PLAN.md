## Common shallow competence curriculum, registered after acquisition failure
Original ordinary 4×4 prefix had ~30% training success but only ~5% heldout,
so test whether insufficient diverse shallow starts caused early acquisition
collapse. This is a new common training distribution, not a causal comparison
against the previous regimen; terminal reward, model, action alphabet,
features, Adam, action horizon, groups and noise intervention remain unchanged.
Use all six depth1/2 reverse-BFS states (two d1, four d2) for all arms. Preserve
original disjoint d3–8 train/test splits. Fixed schedule 300 updates d1–2,
300 d1–4, 300 d1–6, 600 d1–8. Final predetermined prefix update1500.
Qualification: at least 70% verified success on unseen exact d3/d4 roots
at 16 actions/6 internal ticks, 64 trials per root, and ≥95% success on all
six depth1/2 training roots. Both criteria required before a fork. All 4
seeds accounted for, no replacing or cherry-picking. If none qualify stop
and report native acquisition failure, not a noise comparison.
Qualified seeds fork identical weights/Adam/RNG into 600 ordinary vs 600
noise .3 updates on full d1–8. Native terminal evaluation unchanged;
d1/2 now in training, report separately rather than as heldout. Evaluate
frozen at original and stress banks, fixed 3/6/12/24 internal ticks
and native action horizons 16–320. No inference noise; do not use
the solver-hard roots for training, qualification, or selecting updates.
