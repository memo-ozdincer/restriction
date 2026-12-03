# Independent Connect Four transfer: negative

[Predeclared experiment](PLAN.md) from actual prior terminal-only checkpoint1024, standard Connect Four endgames against uniformly exact WDL-optimal opponent, same model/reward/optimizer, no target actions, all training roots from original training set only. Prior checkpoint lost exact sampled win support on 37/128 independent heldout roots (q<.001; pristine none), whose predeclared subset average q=.0000929223. Source heldout .40544 vs tactical .72371. One fixed checkpoint comparison, no distribution inference. Five matched 512-update forks, 262,144 actual game proposals each, identical independent root-index/seed streams (actual adaptive RNG consumption can differ across branches), all optimizer states reset. Actual transition counts differ with rollout termination and are reported. Full frozen evaluation against exact opponent, no external search for actor.

|Fork|Heldout128 mean q|Previously starved37 mean q|Starved still q<.001|Remaining91 mean q|Official327 mean q|Mirrored128 q|
|---|---:|---:|---:|---:|---:|---:|
|continue|0.401689|0.00011999|35|0.564964|0.413033|0.382605|
|reset-all|0.401081|0.00124772|35|0.563651|0.418265|0.384498|
|pristine|0.404444|0.01111205|27|0.564370|0.413315|0.385595|
|freeze|0.410018|0.00005875|36|0.576704|0.416851|0.381859|
|reset-freeze|0.406860|0.00033788|33|0.572149|0.416889|0.374522|

Source official mean ~.413 (previous exact report); weak tactical official .686. **No transfer of targeted-reset rescue.** Reset-all increases tiny mean q among starved roots ~13.4× from source, but pristine is almost9× better still and no fork beats the tactical baseline. Reset-all sacrifices whole heldout mean slightly; official increase ~0.5 percentage points over continued policy is not a compelling result. Freeze existing head actually strongest full heldout mean, though almost no starved recovery. All arms still fail to learn many previously-starved roots.

Raw prespecified-group example: holdout index101 sequence 46325463747662725717463411472. Source q=.00036086; continued q=.000007923; reset-all=.000009632; reset-freeze=.001130; pristine=.182876. This is an actual formerly inaccessible winning state where full restart helps and preserving older representation hurts recovery. Another source index36 sequence6536216742774657576621755314 improves .000965→.036034 in reset-all, but pristine=.081532. These are posthoc examples within preregistered subgroup, not independent result.

Independent board-matrix terminal playback verified all 3,072 archived game paths per fork (15,360 total) and opponent action membership in exact WDL-optimal set, plus exact eval count reconciliation and physical proposal/root digests (verify.py, verified.json). All passed. CPU job3012485 def-zhijing completed successfully: see sacct and logs. Actual transitions ~1.05–1.07M per fork; runtime20–22s each in parallel. Prior model and official source files copied verbatim from standard_discovery_20261203/connect4.

**Decision:** cull general targeted output restart as a method. The pointer-specific exact chronology remains a concrete consequence, but does not generalize to this actual game. [Direct prior art](PRIOR_ART.md) establishes final-layer reinitialization and loss-of-plasticity family already mature. No novelty claim, no repeat/scale/tuning. All jobs done.
