# Failure revival across native puzzles: breadth versus concentration

Two environments, same previously released terminal REINFORCE trainer,
fixed task banks and verified native actions (not LLM or benchmark PPO).
[Initial registration](PLAN.md), [retirement follow-up](PLAN_RETIRE.md).
No mathematical preference, reward shaping, distance label, solution,
repair model or extra proposal enters training. Failed root rollouts
supply prefixes; later *fresh* verifier-accepted suffixes establish a
repaired complete trajectory. The adaptive choice is domain-independent
outcomes-only posterior mixed-signal allocation, not known progress.
The full-prefix variant adds positive retrospective likelihood credit
(norm-matched to original suffix gradient), then reverts to ordinary RL.
The suffix-only comparator never reinforces archived prefixes directly.

## Primary exact held-out success probabilities

| Domain | Common | Ordinary | Uniform suffix→ordinary | Adaptive suffix→ordinary | Uniform full→ordinary | Adaptive full→ordinary | Adaptive full persistent |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sliding | 24.30% |25.49%|**45.21%**|39.30%|35.16%|34.34%|36.06%|
| Sliding deeper |11.96%|13.66%|**33.06%**|27.20%|22.35%|21.06%|22.92%|
| Sokoban |65.74%|65.12%|**68.61%**|68.58%|68.50%|68.15%|63.48%|
| Sokoban deeper |54.67%|53.74%|**57.29%**|57.26%|57.17%|56.71%|51.64%|

Same model, task and RNG schedules as earlier source experiment:
common weights+optimizer digests and full exact probability vectors
match the [peer-puzzles baseline](../peer_puzzles/README.md) for all
8 domain/seed pairs. Ordinary continuation here has 900 updates,
not the prior ordinary-extra (source acquisition budget) schedule;
we do not conflate these controls. Sliding uses 28 train and 307 heldout
roots; fixed-board Sokoban 16/83. Heldout roots may naturally occur as
intermediates; not disjoint mathematical task families or new geometry.
Both policies already competent on training roots at common fork.

Uniform suffix-switch wins over ordinary across all four seeds in both
domains, including deep roots (Sokoban seed45 deep slight tie/loss at
rounding boundary). Sliding effect substantially exceeds other arms;
full-prefix credit is *not* generally necessary for revival, and in
sliding it sacrifices test performance despite more mixed groups.
Sokoban same-depth approaches ceiling, deeper improvement is modest.

| Domain / mode | 42 |43 |44 |45 |
|---|---:|---:|---:|---:|
| Sliding ordinary |21.85|32.13|19.65|28.31|
| Sliding uniform suffix-switch |45.02|52.23|41.03|42.57|
| Sliding adaptive suffix-switch |50.43|47.29|17.39|42.08|
| Sliding uniform full-switch |35.84|40.88|29.42|34.48|
| Sliding adaptive full-switch |29.96|40.71|33.34|33.35|
| Sokoban ordinary |63.06|66.24|66.18|64.98|
| Sokoban uniform suffix-switch |68.66|68.66|68.62|68.48|
| Sokoban adaptive suffix-switch |68.66|68.50|68.52|68.64|
| Sokoban uniform full-switch |68.42|68.63|68.37|68.59|
| Sokoban adaptive full-switch |68.61|68.54|68.62|66.83|

## Mechanism: outcomes-only adaptive selection concentrates repair effort

Distinct repaired (root, depth, state) keys per seed; every repair was
measured by an actual fresh verified terminal continuation. Mean chosen
depth differs by no more than .04 moves in within-credit comparisons.

| Domain/credit | Uniform distinct keys | Adaptive distinct keys | Uniform mixed fraction | Adaptive mixed fraction | Uniform revival hits (4 seeds) | Adaptive revival hits |
|---|---:|---:|---:|---:|---:|---:|
| Sliding suffix |602.50|447.75|4.43%|4.59%|171451|171484|
| Sliding full |842.25|581.00|44.78%|45.33%|149598|146668|
| Sokoban suffix |496.50|319.25|2.22%|2.78%|114317|116010|
| Sokoban full |549.75|356.75|23.42%|24.75%|96698|100207|

Adaptive selects fewer distinct repaired keys in all 16 paired
seed×domain×credit comparisons, despite similar total rescue yield and
slightly higher mixed-group rates. In sliding suffix uniform beats
adaptive in 3/4 seeds with one large adaptive collapse (seed44).
This is consistent with exploitation of a small set of useful states,
not automatic evidence of a causal diversity benefit. Across unlike
credits/schedules within domain the descriptive Pearson relation
of key count to final heldout success is weak negative (sliding -0.126,
Sokoban -0.109); mixed-rate correlation also negative (-0.416/-0.506).
The causal question motivates below's fixed retirement intervention,
not maximizing a handcrafted proxy. Final banks contain deadlocks in
Sokoban (e.g. uniform suffix ~1231 of 2397 keys per seed) and states
without enough remaining horizon in both domains (sliding ~864/2434,
Sokoban ~1450/2397); these oracle labels were computed only after
training, never used by selector. In sliding no reachable captured
state is a true deadlock, but insufficient remaining horizon occurs.

## Follow-up: stop selecting a key once first freshly repaired

One fixed selection change: quarantine exact (root,depth,state) after
any successful group, including all-success; free the active bank slot,
never re-admit repaired key, preserve failed keys and actual prior
prefixes. Identical common fork verified; compare adaptive arms and
original uniform controls with same total schedule. Chosen simultaneous
keys in the same update may finish before quarantine takes effect.

| Domain/credit | Adaptive retained success | Retired-key success | Adaptive distinct repairs/seed | Retired distinct repairs/seed | Uniform success |
|---|---:|---:|---:|---:|---:|
| Sliding suffix |39.30%|40.27%|447.75|634.00|45.21%|
| Sliding full |34.34%|37.94%|581.00|871.75|35.16%|
| Sokoban suffix |68.58%|67.58%|319.25|474.00|68.61%|
| Sokoban full |68.15%|67.64%|356.75|499.25|68.50%|

Retirement partially recovers the sliding concentration loss, especially
for full-prefix credit (3/4 seed improvement), but does not beat blind
uniform suffix on sliding and is negative on Sokoban's overall roots.
Sliding deeper suffix 27.20→28.33%, full21.06→24.59%; Sokoban deeper
suffix57.26→57.30%, full56.71→56.10%. Thus increased distinct repairs
alone insufficient. Dramatically fewer mixed/positive groups do not
preclude improved retained sliding performance. Repeated successful
states can still be useful to a policy; blindly deleting them is not
a universal rule. No further training planned.

### Direct chronology of revived failures

Follow-up records first all-zero fresh revival group, first later
positive fresh revival group, attempted continuations, terminal wins,
and verified source prefix for every retired key. At least **246
(run,key) records** have a strictly earlier update with zero fresh
successes and a later independently verified positive group, beyond
merely reviving an initially failed root trajectory. These include 158
sliding full, 68 sliding suffix, 13 Sokoban full, 7 Sokoban suffix.
Examples, seed42 sliding root42→state162 by prefix [1], depth1:
full-prefix arm zero successes update625, fresh positive update646,
8 verified successes/64 cumulatively; suffix arm zero625, positive992,
32/160 cumulatively. Seed42 Sokoban full arm root814→state815 at depth24:
zero698 then positive867 (1/64 cumulatively). No failed suffix corrections
supplied to learner. These are distinct keys per run, not independent
states across seeds. Initial panel does not persist full per-key history;
it cannot establish earlier-zero/later-positive counts beyond failed
source provenance. Both panels verify retained prefixes and positive
full trajectories; original failed suffixes not retained in entirety,
so archived raw artifact alone cannot independently replay every
original failure beyond runtime `~win` check.

## Provenance, compute and verification

Initial job 2978531 compute def-zhijing, tri0027, 192 CPUs, 15s exit0;
retirement job 2978559 debug same account, tri0013, 23s exit0. All 7/8
source hashes and both result hashes checked per job. Initial 48 and
follow-up 16 continuation runs; each common phase 600 updates,
900 continuation; H32 sliding and H40 Sokoban, group8×32.
Padded continuation budget per seed/arm 7,372,800 and 9,216,000;
common 4,915,200 and 6,144,000 respectively. No external probe bank
or extra rollout acquisition. Active calls, archived prefix reuse,
prefix gradient tokens and unique gradient evaluations logged separately.
Full credit is norm-matched **off-policy** likelihood direction, not
unbiased ordinary PG. For example initial sliding uniform suffix vs
full actual continuation calls 9.03 vs10.83M across four seeds; full
arm additionally 1.21M nominal prefix gradient tokens (compressed
same-prefix weighted evaluations in logs). Thus padded interaction
matched but not identical realized FLOPs; archived prefix verification
also has administrative compute overhead.

Initial local four unit tests, remote same test suite; retest retirement
one unit test local/remote. Independent archive audit verifies 154,920
retained prefixes (2,996,544 moves), 3072 complete revived examples,
frozen probability error <3.9e-8; retirement audit independently verifies
9916 retired prefixes and 34,300 active-prefix/combined-witness records
(859,799 moves), frozen probability error <7.1e-8; event accounting
and common bank/digest match. Runtime replays all rewarded native paths.
Each example is prefix+fresh suffix, not an external repair. Every seed
and arm retained. See [audit.py](audit.py), [audit.json](audit.json),
[audit_retire.py](audit_retire.py), [audit_retire.json](audit_retire.json),
[source.sha256](source.sha256), [source_retire.sha256](source_retire.sha256),
[scheduler_evidence.txt](scheduler_evidence.txt),
[scheduler_retire_evidence.txt](scheduler_retire_evidence.txt),
[raw results](results/), [retirement results](retire_results/).

The numbers support persistent native failure revival without supplied
repairs. They do not support a single universally better point selector
or need for retrospective full-prefix credit. AC/circuit panel results
may favor full credit for sparse coherent gateway access; here suffix
practice alone transfers better. A general selector should distinguish
fresh coverage from repeated reward-bearing execution; maximizing mixed
signal or immediate success is not the objective. A domain-independent
point needs a verified fresh suffix, residual budget conservation,
and final root-only evaluation. Mechanism remains empirical.
