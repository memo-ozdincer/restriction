# The original pinball transfer experiment also contains cross-era complementarity

[Registered plan](PLAN.md), [raw paired counts](results.json), [matched resampling](control.json), [16 complete native trajectories](examples.json.gz), [case visualization](case_617003.png). Local CPU, original frozen controllers, no training. Native simulator and eight checkpoint files from the historical external game workspace are snapshotted under `source_snapshot/` with original-path and SHA256 provenance inside results.json. `PINBALL_ROOT=$PWD/research/experiments/original_method_council/pinball_handoffs/source_snapshot python3 research/experiments/original_method_council/pinball_handoffs/run.py` replays the same experiment. All 32 native checkpoint/seed pair evaluations exactly reproduced original counts. Original physical state (including position, velocity, clock) is preserved at each handoff; no resets. Every selected successful mixed drive independently replayed from the entrance with the actual native controls. Initial run 36.9s, resampling control 32.7s.

## An individual drive worth looking at

Fixed60 seed617003, original entrance test index1, generation150 and generation200 both fail. In fact the generation200 checkpoint fails **all 128** original tests. When the generation150 controller has run for 160 frames, its state is `(x=.2563,y=.2127,vx=.0011,vy=.0127)`. Generation200 alone is elsewhere at `(.2989,.5343,-.0089,.0008)`. Keep the exact generation150 physical state and time, hand control to generation200, with identical action noise from original index1. The ball reaches the hole at frame539. Neither endpoint controller does so alone. The actual path enters the upper part of the board much earlier under gen150, then gen200 navigates other geometry. The intervention is not a forced trajectory or changed goal.

A more severe example: seed617004, both frozen generation150 and200 champions have 0/128 native wins, yet several fixed handoff schedules succeed. Test index12, 150→200 at frame80, full state `(0.1432,0.7379,0.0080,-0.0271,80,0,0)`, reaches the hole at frame583. These are direct path-level witnesses that later training can acquire useful from-midstate behavior without possessing the early path to exercise it. No claim that a deterministic checkpoint selector can solve these exact failed trials, and no claim that specific maneuvers are transferable to new boards.

## Controls prevent an exaggerated claim

For all 8 paired training seeds, evaluate 12 prespecified schedules (six times, two directions) on the same original noise stream. The union is an oracle diagnostic, not deployment. Equal-count 12 native resamples (six fresh noises per endpoint controller) provide a direct alternative for extra test budget.

| Stage pair | Both endpoints fail | At least one fixed handoff rescues | At least one extra native resample rescues |
|---|---:|---:|---:|
|150,200|379|169|199|
|60,150|748|382|530|

For 150→200 stage pair the best panel-wide fixed schedule is actually **200→150 at frame160**, 586/1024 versus 575/1024 gen200 native; it rescues 74 doubly-failed trial IDs and damages 23 doubly-successful IDs. This is posthoc best among fixed schedules, not an independently selected policy. A given checkpoint can be useful at a different part of the path than its native whole-run score suggests. Both directions can sometimes help. Seed617003's best individual schedule 200→150 at frame80 gets 17/128 versus 13/128 and 0/128 diagonal; seed617004 best 2/128 versus 0/128 both. But repeated native resampling accesses more of the successes than enumerating handoff schedules, and zero observed native wins do not mean zero true probability. Do not turn the handoff into a test-time ensemble or claim algorithmic superiority.

This corroborates the **same-input, two-failed executions can contain complementary computation** phenomenon outside latent neural state and Lean text. It is distinct from merely different checkpoints solving different examples. It also gives a concrete negative: handoff is not a superior search mechanism as tested, so the effect is interesting as a raw observation and motivation for new learning operations only. No additional training justified from these counts alone.
