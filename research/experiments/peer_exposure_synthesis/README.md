# Complementary experiences and ordinary specialization: cross-domain panel

User direction (verbatim):
> Complementary experience followed by specialization.
>
> 1. Let independent policies discover mathematics through ordinary RLVR.
> 2. Expose each learner to native computational states discovered by its peers.
> 3. Require it to discover its own successful continuations.
> 4. Let ordinary RL consolidate the resulting capabilities.

## Scope

Follow-up to [AC gateway council](../ac_gateway_council/README.md).
Three independent research tracks plus direct AC specialization and a
discriminating single-donor control. All are benign native discrete-state
terminal-verifier learning tasks, not LLM RLVR. Hypotheses registered
before each job; no gateway, path, distance labels supplied as reward or
learner features. Own/peer matching controls source root/depth/count,
residual horizon; account for source-generation slots; fresh root-only
evaluation. Distinguish equal source acquisition amortized across a
population from training one lone recipient with free extra donors.

## Cross-domain results

| Task | Ordinary + source cost | Own persistent | Peer persistent | Own→ordinary | Peer→ordinary |
|---|---:|---:|---:|---:|---:|
| AC, exact nonrepresentative test groups |14.61%|18.00%|21.75%|18.42%|20.61%|
| Sliding tile |25.45%|25.74%|28.93%|23.97%|27.69%|
| Sokoban |66.14%|65.58%|65.62%|65.70%|67.18%|
| Hanoi |18.70%|18.77%|18.35%|18.91%|18.35%|
| Linear reversible GL4 (hard test bank, H24) |99.25%|99.40%|98.84%|99.12%|99.19%|
| Reversible permutation3 (hard test bank, H24) |99.58%|99.76%|99.78%|99.69%|99.77%|

All are exact numerical finite-horizon estimates within their own task
definitions; do not pool task means. Four paired seeds, donor pools
create dependence across the seeds. AC peer persistent mean improves
all four seeds vs extra ordinary; direct switch improves 3/4 relative
to switch checkpoint and 3/4 vs extra ordinary, slightly lower final
mean than persistent. Control tasks improve further after switch.
Sliding persistent peer beats own and ordinary all four seeds under
original matching, with deeper roots 13.62→16.20%; no universal switch
benefit. Sokoban switch modest improvement all 4 vs ordinary, deeper
55.12→55.35% (3/4). Hanoi no benefit, near-zero harder starts.
Both reversible math H24 learners are near ceiling, so not informative
about solving success; tighter frozen evaluation at shortest distance+2
reveals modest perm3 peer gain (23.37→26.38%, 3/4), not consistent
specialization effect (25.28%). GL4 no meaningful gain.
Tighter-budget diagnostic is not the original trained objective.

Reports: [AC specialization](../peer_ac_specialization/README.md),
[puzzles](../peer_puzzles/README.md), [math](../peer_math/README.md).
Do not claim cross-family generalization from root splits within fixed
native puzzle or AC cyclic family. Natural intermediate overlap may
occur even with disjoint root splits.

## Single-donor discriminator

The earlier pooled-peer condition samples candidate states from three
donors versus one self lineage. Equal selected counts do not eliminate
candidate-pool support and diversity confounds. [Follow-up](../peer_single_donor/README.md)
uses a fixed balanced single donor per recipient and three-way matched
own/single/pooled root/depth/count support, original source banks, same
ordinary budget. Sliding overall exact heldout:
ordinary25.45%, own28.85%, single23.98%, pooled27.50%.
Deeper:13.62%,16.61%,11.08%,14.18%.
Pooled beats single 4/4, but beats own only1/4. The joint support
restriction itself improves own from25.74→28.85%. This is evidence
against a simple universal independent-peer identity advantage, not
a refutation of useful complementary experience. A larger candidate
pool or different state coverage can produce gains without an intrinsic
benefit from a peer. Population collection is charged, but single
recipient with extra external donors would require extra resources.

## Prior art and research interpretation

[Full literature review](../../PEER_EXPOSURE_PRIOR_ART.md).
Restart from successful trajectories, multiple learned rollout policies,
cross-model suffix training, and guidance→ordinary specialization
all have substantial precedents: [PrefixRL](https://arxiv.org/html/2601.18795v2),
[Jump-Start RL](https://proceedings.mlr.press/v202/uchendu23a.html),
[restart distributions](https://arxiv.org/abs/1811.11298),
[PC-PG](https://arxiv.org/abs/2007.08459), [Go-Explore](https://www.nature.com/articles/s41586-020-03157-9).
Do not claim firstness. PrefixRL actually compares own and other-family
successful traces; cross-model not uniformly superior. Our exact matched
equal-lineage state-only comparison was not located in reviewed sources,
not proof of novelty.

Our best framing is an empirical question: can independent learners'
native experiences supply complementary state distributions that broaden
what another learner learns, without transferring actions, weights,
human-designed subgoals or process rewards? Results to date support
context-dependent gains, not a universal algorithm. Specialization
can retain or improve the gains but does not uniformly beat persistent
exposure. The strong AC result stands; sliding donor-count control
shows why further disentanglement matters.

Decision: avoid blind expansion across toy environments or more seeds
for significance. A future discriminating test should compare distinct
lineages with *own temporal checkpoint diversity* and equal candidate
pool/support/unique-state counts. Measure actual recipient pre-exposure
state visitation and frozen continuation probabilities offline, never use
gateway labels to guide training. Select genuinely difficult creative
tasks with competent but not ceiling ordinary policies; no need to
prescribe what missing skill should be. Freeze a single method before
cross-family testing; avoid searching a grid of switch times on evaluation.

All four new Trillium jobs completed exit0: 2978507 AC switch (36s),
2978508 puzzles (12s), 2978519 math (61s), 2978524 single donor (11s).
Exact result checks, path replays and source checksums are in each report.
No outstanding jobs in this panel. Large redundant math exact arrays
are retained locally/on Trillium with inventory; reconstructible from
published saved weights and audit code.
