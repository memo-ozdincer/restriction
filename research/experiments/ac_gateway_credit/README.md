# AC gateway: generic credit dynamics

[Preregistered plan](PLAN.md). All four seeds reproduce the exact prior
ordinary common fork, initial/middle evaluations, logs/counters, final
policy digest and ordinary evaluation JSON. No new proposal settings.
Trillium job 2978371 (def-zhijing, debug, node tri0007, 192 allocated
CPUs / four workers), completed exit 0 in 70 sec; all retrieved source
and result SHA256 checks passed. See scheduler evidence and
results.sha256. Unit test checks ordinary identity, constant-group
handling, standardization, positive-only and episode weights.

All variants improve held-out barrier aggregate, but not consistently;
all lose moderate competence. Padded post-fork slots equal within seed,
individual active calls and optimizer counters saved in per-seed JSON.

| Mode | Barrier /4096 | Barrier entry /4096 | Control /4096 | Moderate /10240 |
|---|---:|---:|---:|---:|
| Ordinary | 131 | 712 | 1233 | 1955 |
| Per-time group std | 307 | 467 | 918 | 1413 |
| Positive-only | 324 | 747 | 973 | 1635 |
| Episode-normalized | 189 | 666 | 1338 | 1592 |

| Seed | Ordinary | Group std | Positive-only | Episode-normalized |
|---|---:|---:|---:|---:|
|42|17|0|0|0|
|43|11|243|5|5|
|44|99|14|301|42|
|45|4|50|18|142|

The largest improvement from EVERY modification occurs on the same
previously observed test root 340520, albeit on a different seed. Exact
64-step finite-graph Markov-chain hitting probabilities calculated
from saved weights (not additional learning) show:

| Seed + mode | Win | Reach useful component | Win given entry |
|---|---:|---:|---:|
|43 ordinary|2.24e-9|1.35e-8|16.63%|
|43 group std|68.84%|69.07%|99.67%|
|44 ordinary|3.11%|3.15%|98.73%|
|44 positive-only|95.79%|96.91%|98.85%|
|45 ordinary|1.41%|1.42%|99.27%|
|45 episode-normalized|59.21%|59.46%|99.57%|

Thus positive-only and episode-normalized reproduce the original
gateway-access effect on two different seeds/credit mechanisms; group
std also unlocks a previously weak continuation policy. This is not
robust: at other roots or seeds the variants can be worse, and the
aggregate improvement is concentrated. Do not treat the four held-out
roots as independent mathematical families (same cyclic-conjugacy family).
All outcomes verified by the original independent replay check.
[Exact per-root recurrence](results/exact_audit.json),
[per-seed and root-level counts](results/summary.json).

The positive-only and length-normalized updates are biased credit
allocation. Positive-only is an on-policy sampled reward-weighted
regression-like update, not unbiased policy gradient. Terminal correctness
criterion is unchanged, and no gateway/length oracle is supplied.
Group std sends less aggregate probability into the low-cap component
but improves completion conditional on reaching it; it is not a general
gateway-discovery mechanism.

Equal-root-weight average exact finite-horizon probabilities (16
seed×barrier-root pairs):

|Mode|Win|Entry|Win conditional on entry (aggregate)|Pairs >1 point better/worse vs ordinary|
|---|---:|---:|---:|---:|
|Ordinary|3.20%|17.66%|18.13%|—|
|Group std|7.55%|11.84%|63.73%|4/3|
|Positive-only|7.80%|18.15%|42.97%|4/3|
|Episode-normalized|5.00%|16.51%|30.29%|2/3|

The aggregate is therefore mostly improved conditional execution
rather than broadly improved access; the individual examples are
exceptions where entry changes enormously. This reinforces the need
for a mechanism with retained competence and consistent transfer,
not merely a positive aggregate.

## Full-trajectory credit follow-up

[Preregistered plan](PLAN_PREFIX.md). Trillium 2978381, def-zhijing
compute partition (debug occupied), exit 0 in 54 s. All 22
retrieved artifact hashes verified and exact previous common and
suffix-only branch result reproduced in all four seeds. Added only
positive prefix gradient from verified concatenated trajectories;
old prefix is from archived failures, so this is an off-policy
self-imitation term. Norm-matched arm L2-normalizes augmented gradient
to its own suffix-only gradient norm.

|Mode|Barrier/4096|Entry/4096|Control/4096|Moderate/10240|
|---|---:|---:|---:|---:|
|Suffix branch|330|757|1513|2254|
|Full prefix|205|1010|114|1580|
|Full prefix norm-matched|304|1367|821|2003|

Per-seed barrier wins/entries (1024 trajectories per seed):

|Seed|Suffix branch wins/entry|Full prefix wins/entry|Full norm wins/entry|
|---|---:|---:|---:|
|42|0/150|0/71|116/317|
|43|0/1|3/85|26/316|
|44|94/353|3/307|16/409|
|45|236/253|199/547|146/325|

Norm-matched full-prefix credit consistently increases probability of
entry on average across four barrier roots in every seed, relative to
both ordinary and suffix-only branch. This is the first consistent
effect on *access* in this track, not yet improved full problem-solving.
Completion from entry is substantially worse, and non-barrier
competence is harmed. Raw prefix credit is especially destructive.
See [exact per-root audit](prefix_results/exact_audit.json),
[sampled per-root counts and extra gradient tokens](prefix_results/summary.json).

Exact equal-root weighting gives ordinary suffix branch 8.38% wins,
18.37% entry, 45.65% conditional; raw full prefix 5.03%, 23.92%,
21.04%; norm-matched full prefix 7.98%, 34.39%, 23.21%.
All four seed averages of entry improve under the norm-matched
mechanism (14.24→31.35%, 0.14→32.41%, 33.57→40.12%,
25.51→33.66%); this is not improvement on every individual root.
The consistency argues that the positive prefix term does change
access dynamics rather than merely shift random outcomes, but the
tradeoff in conditional competence precludes claiming higher useful
end-to-end performance.

Post-fork aggregate compute (four seeds): equal 58,982,400 padded
native proposals per arm; realized active calls suffix 27,438,804,
full35,215,506, norm31,531,634. The two prefix arms use 770,126 and
1,075,321 extra prefix-gradient tokens respectively, and 41,157 /
58,333 positively credited historical prefix episodes; optimizer
updates 3502 /3491 /3583. Prefix raw gradient L2 sum across updates
54.93 /77.85 versus suffix norm sums38.65 /44.09. Thus adding
retrospective prefix gradients is a substantial alteration of the
update direction; norm match controls overall magnitude but not
gradient token overhead or realized interactions. No extra proposals.

Source audit: the original submitted PLAN.md (before the later exact-DP
diagnostic appendix) is preserved at git commit 0c53fe5 and matches
91156cce1b22fe5d2a4cf9b8b0983cefd560eb399ee99d39cac024d16ed1aa01,
the recorded remote SHA. Independent stored-path replay audited
1,185 examples (579 wins) in the credit panel and 1,102 (495 wins)
in the prefix panel; every accepted original training and evaluation
trajectory was independently replayed by the native runner.

## Integrated specialization: access first, execution second

[Preregistered switch plan](PLAN_SWITCH.md). Trillium 2978418 (compute
partition override while debug occupied, def-zhijing), completed exit0
in 52 sec; 26 retrieved output hashes verified. The exact 600-update
common phase and first 600 post-fork cumulative logs reproduce both
persistent arms bit-for-bit; RNG stream is preserved over phase split.
No extra proposals or training steps. At update1200 (of 1500) stop
branching/old-prefix credit entirely and use original root-only RL for
remaining 300, without changing policy architecture/actions/reward.
Control switches at exactly same time from suffix-only branching;
persistent historical arms also provide context.

| Method | Held-out barrier wins /4096 | Entry /4096 | Control /4096 | Moderate /10240 |
|---|---:|---:|---:|---:|
| Ordinary only (historical exact reproduction) |131|712|1233|1955|
| Persistent suffix branch |330|757|1513|2254|
| Persistent norm-matched full prefix |304|1367|821|2003|
| Suffix branch at switch |290|696|1018|2220|
| Suffix branch → ordinary |312|840|1453|2420|
| Norm-matched full prefix at switch |250|1264|454|1751|
| Norm-matched full prefix → ordinary |**569**|1315|1467|2010|

Exact finite-horizon recurrence corroborates:

| Method | Barrier win | Entry | Win given entry |
|---|---:|---:|---:|
| Ordinary |3.20%|17.66%|18.13%|
| Persistent suffix branch |8.38%|18.37%|45.65%|
| Persistent norm full prefix |7.98%|34.39%|23.21%|
| Suffix at switch |7.26%|16.77%|43.26%|
| Suffix → ordinary |7.98%|21.14%|37.74%|
| Norm prefix at switch |5.94%|29.33%|20.27%|
| Norm prefix → ordinary |**13.45%**|**31.79%**|**42.30%**|

This is the clearest positive mechanism-level result: explicit verified
credit to historical approaches improves entry during expanded-credit
training, which alone harms downstream execution; ordinary specialization
then recovers conditional execution without losing mean access. It also
recovers aggregate control/moderate competence relative to ordinary only
(although moderate remains below the suffix-switch control). This is an
interaction of exposure, verified retrospective prefix credit, norm
control, and subsequent ordinary training, not a claim any one is sufficient.

Per-seed held-out barrier wins:

|Seed|Ordinary|Suffix persistent|Norm persistent|Suffix→ordinary|Norm→ordinary|
|---|---:|---:|---:|---:|---:|
|42|17|0|116|0|173|
|43|11|0|26|20|165|
|44|99|94|16|38|55|
|45|4|236|146|254|176|

End-to-end improvement is not universal but 3/4 seeds outperform the
ordinary and matched suffix-switch controls. All four have substantial
wins rather than one seed driving all. Strongest localization caveat:
486 of 569 sampled final wins occur on the original gateway root340520.
No claims of cross-family generalization. Root-level exact results at
that presentation are especially useful:

|Seed|Ordinary exact win|Norm prefix at switch: win/entry/conditional|Norm prefix→ordinary: win/entry/conditional|
|---|---:|---:|---:|
|42|1.79e-7|0.07%/1.97%/3.54%|66.09%/70.30%/94.01%|
|43|2.24e-9|0.26%/6.12%/4.18%|63.82%/71.05%/89.82%|
|44|3.11%|0.04%/39.33%/0.10%|0.013%/0.56%/2.25%|
|45|1.41%|61.29%/69.88%/87.71%|59.35%/60.51%/98.08%|

Three seeds independently realize a large ordinary-root success at the
same held-out gateway under one fixed treatment. But one loses access
substantially, and the result must be checked across all 400 barrier
states, not simply this historical representative. Parent council
conducts the frozen broad audit; no more training in this track.

[Exact DP, including switch checkpoints and stored replay audit](switch_results/exact_audit.json),
[per-seed counters and per-root sampled metrics](switch_results/summary.json).

## Joint mechanism interpretation (no further training)

Council [temperature-distribution track](../ac_gateway_exploration/PLAN.md)
shows that widening exploration can improve aggregate wins (stepwise
temperature mixture then ordinary:511/4096) but does not by itself
produce the consistent access effect of verified retrospective credit
(735/4096 entries versus ordinary712). The joint [mechanism track](../ac_gateway_mechanism/README.md)
finds gradient projection worsens aggregate and has limited evidence
that train-root gradient conflict explains held-out behavior.
Consequently neither generic marginals nor deconflicting training
objectives is enough to explain the specific gateway phenomenon.

More revealing: the separate peer-experience mechanism supplies
successful native training-state prefixes from independent lineages,
and matched peer support/depth improves exact barrier success13.47%,
entry33.49%, with held-out control/moderate competence retained.
Our full-prefix self-imitation plus ordinary specialization achieves
very similar exact wins13.45%/entry31.79% from one's own initially
failed experiences; it does not require peers to have solved the
prefix's original task first. The shared insight is that exposure
to complementary useful states needs to be converted into effective
approach behavior and coherent downstream execution. Merely giving
rare actions probability or balancing gradient directions does not
guarantee that conversion. Distinct lineages supply complementary
experience, retrospective proof verification credits an actual
approach, and ordinary specialization consolidates execution.
These are complementary findings, not established additive effects.

Potential general design, not another launched experiment: combine
model-generated (possibly cross-lineage) trajectory experience and
verified root-to-terminal retrospective credit, with explicit control
of update magnitude and a return to standalone ordinary RL. This
uses only native environment states and terminal feasibility, never
human-supplied intermediate mathematics. However peer-matched sharing
already retains ordinary skills better on the current narrow task bank,
so do not presume the full composition helps. The next informative
decision concerns fresh mathematical barrier families and whether
these methods retain independent capability there. The large gains
from both mechanisms are localized to root340520 in current held-out
representatives. Final broad audit by council checks all 400 starts
and distinguishes representative effects from within-family robustness.
