# Fixed-bank retrospective revival diagnostic
Registered after initial results: adaptive full wins 758/4096 representatives
and 25.91% exact nonrepresentative vs 569/4096 and 19.19% uniform full,
but loses ordinary control/moderate competence. Adaptive selected more mixed
groups and fewer distinct repaired state/depths. Did failures unrepairable
under common policy become repairable after training, or would a fresh retry
succeed just as often? Construct a separate fixed archive from actual common
policy root failures on training roots, 32 source attempts per root,
up to 8 uniformly sampled distinct failed rollouts per root. Uniform depth
1..63 from each selected failure. Every arm uses same bank for its seed,
32 fresh suffix attempts each per point, native horizon minus prefix length.
Common 32 first attempts and independent common 32 repeat controls; switch
and final each arm use same continuation randomness as repeat control.
Every terminal success independently replayed by original verifier code.
Record fresh win counts and active actions, source prefix and original failed
endpoint, root/category, depth, initial vs repeat success, first all-fail then
later success. Also compute average realized negative log probability of
archived prefix under current policy, purely after training; test whether
newly repairable snapshots were previously low-probability approaches.
This is a retrospective frozen audit, NOT training-bank event history; does
not establish causal rescue timing, exact score trends or actual selection
events. No extra training. No heldout states selected as roots.
