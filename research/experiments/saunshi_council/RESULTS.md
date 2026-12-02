# Saunshi follow-up council — local feasibility results, 2026-12-02

The authorized Trillium alias refused authentication throughout the session
(`Permission denied (keyboard-interactive,hostbased)`). User notified to
reconnect; no alternate account or host. The three council agents prepared
full source/Slurm scripts and ran tractable local CPU pilots using isolated
Python3.13 / Torch2.15 / NumPy2.5.5, at most two single-thread training
processes per agent. 28 local training endpoints completed (24 soft-sharing
forks, 2 p-hop, 2 symbolic equation). No remote job was submitted. Larger
acquisition panels remain unsubmitted; failures below argue against
indiscriminately scaling them. These are paper-inspired reduced tasks, not
reproductions of Saunshi et al.'s numerical benchmark results.

## 1. Soft weight sharing (actual competent checkpoint; primary result)

[Report](../saunshi_soft_tying/RESULTS.md). Three existing static-memory
pointer CE checkpoints all qualified on 1–4 hops. They see random key/value
records, no matching edges, and iteration count equals requested hops.
Fork each original tied 10,224-parameter processor into four periodic
35,856-parameter block copies with identical initial weights, independently
cloned original Adam moments, and common task streams. Compare unrestricted
free copies, cosine distance λ=.1 /10, and original hard tie. Same terminal
CE or group-centered terminal RL, 600 updates and equal recurrent work;
regularization overhead counted separately. State is not forced to stabilize.

Exact mean greedy accuracy, 3 matched local seeds (%. frozen archived
source scores); every intermediate hop correctness and same-multiset
changed-answer rewire both-correct scores:

| Objective | Condition | Native4 | 11 hops | 15 hops | Entire 15-hop path | Rewire pair both |
|---|---|---:|---:|---:|---:|---:|
| Frozen CE | original | 99.87 | 74.74 | 30.86 | 27.34 | 64.64 |
| CE | hard tie | 98.70 | 64.19 | 16.67 | 13.54 | 52.28 |
| CE | free blocks | 99.09 | 64.19 | 30.73 | 27.86 | 54.08 |
| CE | soft .1 | 99.74 | 72.66 | 31.51 | 28.39 | 61.95 |
| CE | soft 10 | 100.00 | 82.81 | 34.11 | 32.03 | 74.53 |
| RL | hard tie | 98.83 | 71.48 | 40.49 | 35.29 | 50.19 |
| RL | free blocks | 97.27 | 34.90 | 16.15 | 8.85 | 17.68 |
| RL | soft .1 | 95.18 | 25.78 | 11.33 | 3.65 | 10.86 |
| RL | soft 10 | 99.09 | 66.93 | 20.96 | 17.19 | 51.69 |

Strong cosine sharing improves supervised progress over free/hard and
modestly exceeds frozen at longer depths. It does not beat hard tying in
terminal RL, where hard tying has much fewer unique parameters. Soft tying
is not equivalent to exact tying (difference in parameter aggregation and
Adam dynamics); objective dependence is substantial. Local numerical backend
and update trajectories differ from earlier Trillium continuations; compare
within this matched local panel, not across historical training conditions.

### Frozen phase interchange

The normal periodic four-block execution can suppress a useful local transformation. For the seed44 weak-soft RL endpoint, usual periodic15-hop exact is 27/256; repeatedly running each individual block 15 times gives 13/62/120/172 of256. Block3 alone 67.19% vs usual10.55%, no weight updates. This is a post-hoc standout, not a validated inference selection policy, and the all-seed mean single-block diagnostic remains below hard RL. No claim that the policy discovered this schedule. The observation directly motivates investigating whether learned computations remain available in individual transformations even when their combined use fails.

## 2. Learned logarithmic computation depth

[Report](../saunshi_log_depth/RESULTS.md). Paper p-hop mapping on raw tokens,
reduced planted-chain generator, mixed p query, 8,964-parameter tied causal
attention with six loops. One 1,600-update CE/noisy-CE paired local seed.
Native p1 94/128→100/128, changed-answer pairs82→96/128; p2–4 near shortcut
baselines, p16 43→40/128 and zero changed-answer pairs both correct in both
arms. The larger trained paper models are not reproduced. No native
qualification, no evidence of learned logarithmic-depth execution, no claim
about a perturbation of an already competent native p-hop model.

## 3. Symbolic i-GSM-inspired dependency equations

[Report](../saunshi_igsm/RESULTS.md). Shuffled typed equation records,
finite-field arithmetic, exact independent recursive interpreter, 800
updates single-seed paired terminal CE local fallback. Tied six-loop 12,485
parameters vs untied six-layer 55,525 parameters, same recurrent compute.
Native D0/1/2/3 (128 each) tied54/26/26/23, untied43/25/29/22; neither
qualifies, no noisy RL suffix. Frozen diagnostic removes distractors using
oracle relevance **only at evaluation**, identical underlying problems.
D0 tied54→121/128, untied43→76/128. D1–3 remain chance even without
irrelevant equations. Thus partial literal lookup exists, but arithmetic
execution not acquired; not a pure stability/scheduling failure. All
primary exact counts independently replayed. No comparison to full i-GSM
paper performance.

## Decision

The soft-sharing experiment provides a meaningful conditional result beyond
mere retention (each loop's mathematically different target scored), but
not a breakthrough on native RL acquisition or logarithmic-depth discovery.
The strongest candidate for subsequent work is a competent published
architecture on an actual nontrivial parallelizable problem, with fixed
compute-vs-accuracy curves and no imposed execution schedule. Do not scale
acquisition-failed synthetic variants merely in the hope of success.
