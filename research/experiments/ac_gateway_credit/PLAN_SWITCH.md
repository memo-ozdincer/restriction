# Recover execution by specializing after expanded credit

Registered 2026-11-30 before switch-run. Full-trajectory norm-matched
prefix credit improved mean barrier-region entry in every seed
relative to exact suffix-only and ordinary control, while conditional
completion and non-barrier competence fell. Hypothesis: temporarily
use verified historical-prefix credit to restore approach behavior,
then switch to original ordinary root-only learning to consolidate
end-to-end execution without losing it. This is a mechanism-specific
test of the observed access/utility tradeoff, not more replications.

Same original common600 updates, then 600 post-fork updates with
norm-matched verified full-prefix branching followed by 300 ordinary
root-only updates. Control: same switch schedule but prior suffix-only
branching, with identical ordinary final phase. Historical persistent
branch, prefix norm and ordinary controls available as exact saved
counterparts. Phase split preserves the original proposal RNG stream
via same RNG object across switch, so first 600 post-fork updates
match corresponding persistent arm history. No additional updates
or proposals, no change to terminal reward/task/action/model,
no criterion from held-out success. The switch time 600/900 is
fixed and not tuned. Save exact switch and final weights plus
paired evaluation; no more runs based solely on improving scores.
Exact finite-horizon audit at switch/final to separate entry
probability from downstream recovery, compare full unassisted
root performance and retain all control/moderate counts.
