# Follow-up: retirement after independently verified fresh repair

Registered after initial panel, before this follow-up. Uniform revival
exceeded adaptive revival in sliding, despite roughly equal rescue hits
and slightly fewer mixed groups. Adaptive yielded substantially fewer
unique repaired keys, with mean selected depths within .04 moves of
uniform. This is not causal evidence that distinct keys determine
performance across unlike interventions: pooled correlations are weak
negative. Test whether adaptive's preference for repeatedly useful
points wastes opportunities to revive other failures.

Change exactly one selector factor: quarantine a (root,depth,state) key
permanently after its first fresh verified successful continuation, even
if all candidates succeed. The key cannot re-enter by later root capture;
the active slot is freed; prior prefix and repair evidence remain in its event log. No reward for
novelty, no partial-verification signal, no solver filter. Failed-but-
untested or repeatedly unsuccessful keys remain eligible in native
reservoir; selection still depth-stratified 25% uniform/75% posterior
p(1-p). Use ordinary fallback if no eligible key. This rule deliberately
trades repeated credit at repaired starts for breadth; it can also harm
learning if repeating proven routes is important.

Reuse the exact original source and common baseline, 600+600+300,
identical proposal budgets and seeds, only adaptive suffix-switch and
adaptive norm-full-switch with retirement enabled. Original adaptive,
uniform and ordinary records reused after exact common fork check.
Record per-key first zero-group, first success, pull count, fresh
success count and retirement, including evicted records; event history
is audit-only. Test if unique repair count rises and final held-out
success improves, especially deeper sliding tasks, relative to
adaptive with no retirement. More repairs without standalone gain
falsifies the breadth-only explanation. No further training planned.
