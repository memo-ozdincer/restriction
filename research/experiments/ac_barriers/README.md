# AC primitive barriers: ordinary learning, failed-state branching and coherent exploration

## Summary

An exact finite graph exposed mandatory one-letter complexity excursions.
The ordinary learner acquired competent training behavior but struggled to
apply that behavior to distinct held-out barrier presentations. Uniform
random behavior was no harder on these paired barrier roots. Blind
failed-state branching improved aggregate held-out barrier success, but
one seed/root drives the improvement. A full frozen-policy recurrence
shows exactly why: ordinary training had acquired downstream execution
conditional on crossing into the solvable region, yet rarely crossed.
Branch training substantially changes the approach to the same gateway.

This is an informative small neural policy experiment; no result about
ordinary PPO reproduction, large ACSolverX, LLM RLVR or the unresolved
Andrews–Curtis conjecture is claimed. See [PLAN.md](PLAN.md) for registered
hypotheses and bounded adaptation after initial offline graph enumeration.

## Exact graph and task bank

Use the 12 elementary operations from [Shehper et al. 2025](https://arxiv.org/html/2408.15332v2):
four right-multiplication moves by the other relator or its inverse;
eight conjugations by a signed generator. Ordered raw freely reduced pair
of relators; no free rotation, conjugation, inversion or exchange. Invalid
over-cap actions masked. Total reduced length cap 11, not the published
per-relator cap; this is deliberately a smaller finite graph. Each
legal action's inverse independently confirmed by the inverse column.
Identity-connected component: **350,356 vertices**. Four signed trivial
goal orientations in that component are (x,y), (y,X), (Y,x), (X,Y).
At cap 10, 84,996 vertices belong to the goal component, and 400 length-10
vertices outside it become reachable at cap 11.

Every selected barrier root therefore has true minimum maximum total
length 11 under this exact elementary move alphabet: full cap-10
component closure establishes the lower bound, and native-action replay
at cap 11 provides the upper witness. This is not a substitution-graph
certificate or a claim about the unresolved AK(3) presentation. Matched
controls have an independently replayed cap-10 path. All matched pairs
have source length 10, same shortest distance to any signed trivial goal
in cap-11 graph, same legal action count. Distances 10–12, degree 4–5.
All 400 barrier candidates are one family when cyclic relator conjugacy
is quotiented. Simpler signed generator relabelings and relator
exchange/inversion give 13 groups. One representative per group; nine
paired groups train and four test. Thus this is held-out representation
robustness *within one barrier family*, not cross-family mathematical
generalization. Additional moderate starts: 20 train, 10 test, exact
shortest distances 2–6. [Bank with native witnesses](results/bank.json).

## Learning design

100-dimensional positional one-hot input for two padded words; shared
32-unit tanh MLP, 12-action categorical policy, group-centered
REINFORCE/Adam (not PPO). Four independently seeded policies. Every
update uses 8 root groups of 32 samples of horizon 64; four hard,
four moderate. Root schedule identical between arms within seed.
600 ordinary terminal-only updates, then exact common optimizer/weight
checkpoint fork into 900 additional updates in each arm:

* **Ordinary:** root starts and terminal reward 1.
* **Branch:** half root starts, half native snapshot starts drawn
  uniformly from per-root bounded reservoir of failed root trajectories.
  Each archived proposal selects one random positive-depth state from
  a failed episode, reservoir sample of 256 per root. No distance,
  witness or preferred route exposed. Remaining horizon is reduced by
  prefix length; train suffix only, verify the full prefix+suffix.
* **Shape:** ordinary starts, same terminal reward plus
  -min(current resulting length,10)/1000 at nonterminal steps.
  This follows published reward scale but is a *post-competence*
  shaping ablation, not published-policy reproduction. Since penalty
  is capped at 10, length-10 and length-11 states have the same
  immediate penalty. A worse barrier outcome is not direct evidence
  that the specific excursion receives a larger instantaneous penalty.

No process reward in ordinary or branch. Oracle graph distances and
barrier labels used only in offline task construction/evaluation, not
policy input, reward, branch selection or training updates. Every
rewarded path was independently replayed using iterative string
cancellation rather than the graph's stack reducer. In addition, 10,000
random native transitions were independently checked, including over-cap
masking, all certificate paths independently verified, 3 unit tests pass.

Forks have identical padded slots (9,830,400 common; 14,745,600 per
continuation per seed), task schedules, model capacity and optimizer.
Active primitive interactions differ because successful episodes stop
and branches have residual budgets. Across four seeds, continuation
policy calls ordinary 30,182,853; branch 27,438,804; shape 28,900,261.
Branch restores represent 14,703,840 prior prefix moves (already
generated, not fresh policy calls). Additional native replay computation:
ordinary 9,031,685 moves, branch 7,699,828, shape 7,591,269.
No claim of exact realized compute matching. Replay uses all prefix
moves for every branch success; archive generation counted in ordinary
failed trajectories. Frozen root-only evaluation has same horizon and
number of proposals; actual calls reported per case.

## Uniform discovery control

A finite-horizon floating-point recurrence over the full exact graph
gives uniform legal-policy hitting probability (not a Monte Carlo
estimate). Mean across 13 matched pairs:

| Horizon | Barrier probability | Control probability | Barrier escape into cap-10 solvable component |
|---:|---:|---:|---:|
| 16 | 4.353e-7 | 2.247e-7 | 2.35% |
| 32 | 9.840e-6 | 7.228e-6 | 9.01% |
| 64 | 7.354e-5 | 6.971e-5 | 24.06% |
| 128 | 3.352e-4 | 3.757e-4 | 46.82% |

At horizon64, every held-out barrier member is slightly *easier* under
uniform exploration than its matched control (mean 7.012e-5 vs 6.135e-5).
Exact pair-level results below; [all recurrence records](results/uniform_exact.json).
This provides unusually clean evidence that a larger learned difficulty
gap is not simply a consequence of uniformly rarer initialization-time
successful trajectories. It does not identify barriers as the sole
cause, since paired structure differs.

## Learning results (unassisted root-only tests)

| Evaluation | Barrier train | Control train | Moderate train | Barrier held-out | Control held-out | Moderate held-out |
|---|---:|---:|---:|---:|---:|---:|
| Initial | 0/2304 | 1/2304 | 41/5120 | 0/1024 | 0/1024 | 13/2560 |
| Common ordinary checkpoint | 618/2304 | 752/2304 | 4083/5120 | 11/1024 | 151/1024 | 311/2560 |
| Ordinary continued | 4341/9216 | 5111/9216 | 17900/20480 | **131/4096** | **1233/4096** | **1955/10240** |
| Failed-state branching | 4074/9216 | 5600/9216 | 17775/20480 | **330/4096** | **1513/4096** | **2254/10240** |
| Length shaping | 3837/9216 | 4856/9216 | 17394/20480 | **41/4096** | **1199/4096** | **1466/10240** |

Held-out final ordinary barrier success 3.20% vs control 30.10%,
despite similar initial uniform probabilities. Train gap smaller
(47.1% vs 55.5%). Branch 8.06% held-out barrier vs 3.20% ordinary;
control 36.9% vs 30.1%. **This is not a robust generalization gain**:
barrier gain driven by one seed/root combination. Final paired counts
on 4 held-out barrier roots (1024 draws per seed):

| Seed | Ordinary | Branch | Shape |
|---:|---:|---:|---:|
| 42 | 17 | 0 | 0 |
| 43 | 11 | 0 | 0 |
| 44 | 99 | 94 | 41 |
| 45 | 4 | 236 | 0 |

Pair-level behavior is also uneven. Each entry below is barrier/control
counts pooled across four seeds; common n=256 per member,
final n=1024. All pairs root length 10, respective certified minimax
11/10. H64 uniform probabilities listed in units of 1e-5.

| Pair | Split | Distance | Degree | Uniform | Common | Ordinary | Branch | Shape |
|---:|---|---:|---:|---|---|---|---|---|
| 0 | test | 12 | 4 | 6.59/5.48 | 0/88 | 0/732 | 0/765 | 0/940 |
| 1 | train | 12 | 4 | 6.39/5.31 | 60/0 | 256/0 | 510/255 | 256/256 |
| 2 | train | 11 | 5 | 6.02/7.30 | 127/64 | 765/512 | 512/761 | 511/256 |
| 3 | test | 11 | 4 | 7.25/6.60 | 9/0 | 36/0 | 65/2 | 41/1 |
| 4 | train | 11 | 4 | 7.29/5.85 | 0/0 | 510/256 | 256/511 | 256/256 |
| 5 | train | 11 | 4 | 7.33/5.54 | 63/126 | 256/767 | 504/512 | 512/511 |
| 6 | train | 11 | 4 | 7.01/6.60 | 0/73 | 508/767 | 252/766 | 511/766 |
| 7 | train | 11 | 4 | 8.11/5.47 | 0/109 | 510/763 | 256/763 | 256/1021 |
| 8 | test | 11 | 4 | 6.83/6.41 | 0/0 | 13/0 | 248/8 | 0/2 |
| 9 | train | 11 | 4 | 7.15/6.24 | 249/192 | 1024/1022 | 1019/765 | 1023/1024 |
| 10 | test | 11 | 4 | 7.38/6.05 | 2/63 | 82/501 | 17/738 | 0/256 |
| 11 | train | 10 | 4 | 9.14/6.67 | 61/64 | 256/512 | 511/760 | 256/255 |
| 12 | train | 10 | 5 | 9.12/17.10 | 58/124 | 256/512 | 254/507 | 256/511 |

Thus aggregate barrier disadvantage is not universal; two held-out
control roots have zero ordinary success while their barrier partners
are occasionally solved.

### What happens before the failure?

Held-out barrier trajectories need reach length11 then transition into
the low-cap (<=10) component that connects to the trivial goal.
Reaching length11 alone does not imply escape.

| Policy | Reaches length11 | Enters low-cap component | Finishes | P(finish | entry) |
|---|---:|---:|---:|---:|
| Initial random weights | 985/1024 | 231/1024 | 0/1024 | 0% |
| Common checkpoint | 531/1024 | 115/1024 | 11/1024 | 9.6% |
| Ordinary | 2694/4096 | 712/4096 | 131/4096 | 18.4% |
| Branch | 2606/4096 | 757/4096 | 330/4096 | 43.6% |
| Shape | 2340/4096 | 331/4096 | 41/4096 | 12.4% |

Ordinary training sharply reduced initial use of the high-length shell
and escape rates even as it acquired successful execution. This is
consistent with suppressing useful detours on held-out roots. It is not
proof that length itself explains the suppression.

## Centerpiece: one learned mathematical gateway is nearly inaccessible

Seed45, held-out barrier root id340520 = (XyXYY,YXXYX).
Ordinary 4/256 vs branch 235/256. Fresh reload audit reproduces 5/256
vs 224/256. This is a specific large policy change, not sampling noise.
To understand it, reconstruct the entire cap11 learned-policy Markov
chain from saved weights, numerically compute exact finite-horizon
hitting probabilities, and decompose probability by first entry into
the cap10 solvable component. No training or further intervention.

| Policy | Probability of entering cap10 component | Success probability | Success conditional on entry |
|---|---:|---:|---:|
| Ordinary | 1.4216% | 1.4112% | **99.27%** |
| Branch | 91.7452% | 91.6966% | **99.95%** |
| Shape | 0.3958% | 0.3440% | 86.90% |

**Ordinary already knows almost exactly what to do once it reaches the
gate. The bottleneck is getting there.** Branching changes the
probability of approaching the same solution region, not the feasibility
or downstream mathematical capability of the verifier.

The dominant first entry state is the same for both policies:
id325134 (YXyXY,XYxxy), reached through edge id291599 action3 ->325134.
That entry contributes 1.406% (ordinary) vs 87.58% (branch) absolute
success probability. In a fresh route-diversity audit (1024 draws each),
ordinary 17 wins all first enter through that edge; branch 941 wins,
894 entering via that same edge. Ordinary has 4 unique loop-erased
action trajectories, branch 60 (211 distinct raw sequences). Two top
branch loop-erased sequences account for 483 and 170 wins; not evidence
of 60 distinct mathematical ideas. The ordinary and branch top sequences
share the same long suffix and major crossing operation. The branch
policy may discover a better approach to an existing region, not a
new mathematical transformation family.

At the initial state, action4 probability ordinary98.29%/branch73.62%,
action7 1.70%/25.39%, action10 0.000699%/0.998%. Action10's successor
has ~94.92% chance of solving under the ordinary policy within 63
steps, but ordinary policy assigns this gateway approach virtually no
probability. The branch policy also makes the dominant action4 successor
much more promising (~98.76% vs ordinary~1.40%). Therefore this is not
simply restoring one rare first move; several approach states have
changed.

Reservoir records were not persisted beyond summary counters; the
observed route cannot be causally tied to any specific historical
branch reset or rewarded continuation. Future diagnostic worth
considering, without launching more training just for significance:
retain reservoir provenance and inspect whether entering gateway
states via failed prefixes changes the approach transition probability
after the associated update. [Route audit](results/route_audit.json).

## Coherent frozen lineage mixing

Use the same four final seed policies; episode mode chooses one
uniformly at episode start, step mode resamples uniformly at each
action. Both count one policy evaluation per active move, same horizon
and proposals. Their state-conditioned marginal policy distributions
do not necessarily match because episode selection and visited state
become dependent. These are inference ensembles, not training results,
and cannot establish capability of one policy.

| Arm | Barrier episode/step | Control episode/step | Moderate episode/step |
|---|---|---|---|
| Ordinary | 74/137 of 2048 | 613/100 of 2048 | 979/1174 of 5120 |
| Branch | 167/120 | 761/108 | 1132/1401 |
| Shape | 27/72 | 585/127 | 741/1216 |

Coherence strongly helps matched controls, but on ordinary and shaped
barrier roots independent stepwise mixing wins. No broad support for
the hypothesized coherent-detour advantage. Learned-policy interference
may differ by task. The positive branch result is standalone.

## Provenance and verification

Trillium CPU job 2963442, def-zhijing debug, tri0287, 192 allocated CPUs
(used four worker processes; whole-node accounting), completed 58s
exit0. Source staged to /scratch/memoozd/rrl/ac-barriers-20261128-01;
source snapshot commit includes registered scripts before submission
(see parent project milestone). Every staged source hash matched
remote; original SHA-256 for graph.py
5529e5d25750e5144ef23a418f654998a03ce9cac91fa52f10efbceb897b550d,
run.py ea446890d0df320534ec6bd50a1b5f01e59eba5ce656430300ffe52e5ce003f7,
test_graph.py b1059ab751b77578079fd32c857c0919756df7db180d86a269e0b1d0da99af59,
original PLAN.md 2e7cff1b2817555f0c21cef896fce37f75456a25edbcbc8a147635cfa17f48ce,
sweep.sbatch 101c9d8e50c4ed2fdad02d78fed87579ed831e6fe0e84e7335cd2c1d67dc32fa.
PLAN.md subsequently updated locally to register offline diagnostic
audits; its original form is preserved in the submission snapshot.
All 25 cluster result checksums independently matched. Local
[reload audit](results/reload_audit.json) additionally rebuilt exact
graph hash, loaded all 12 final checkpoint weights, independently
replayed 842 retained examples (408 successful) and drew fresh
held-out evaluations. Fresh seed45 effect persists, other seeds not
outperforming. Full verification occurred online for every training
and evaluation win. Bulk model weights are tiny (all 16 <250 KB total)
and compact artifacts tracked.

Reproduce: from this directory, set OPENBLAS_NUM_THREADS=1;
python -m unittest -v test_graph.py; python run.py --workers 4 --out results;
python uniform_exact.py --out results/uniform_exact.json;
python reload_audit.py --results results;
python route_audit.py --results results. Source code, full task bank,
model weights and per-seed logs in this directory. No subsequent
training launched after these findings.
