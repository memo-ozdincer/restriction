# Frozen Andrews--Curtis mathematical transport and failed-state audit

## Registered hypothesis and plan (prior to evaluation)

A frozen policy with known provenance can solve some familiar relator strings
but may fail on mechanically related presentations even when exact elementary
AC witnesses transport to the new representation. An independent diagnostic
asks whether failures nevertheless reach states lying within a small certified
substitution distance of triviality. The question is discovery and transfer,
not proof of a failure of AC or ordinary terminal-only RLVR.

Upstream ACSolverX 6a12515fe1d95178a483b76d5553266e61122417, public 610model
checkpoint 1000, canonical length cap 24 per relator. Use unchanged network,
native action encoding, native stochastic policy distribution. Evaluation
uses 16 independent rollouts per input, 150 substitution steps each,
common random keys per paired input index (recorded seed 20261128), no
beam search and no training. This is a deliberately smaller policy-only
probe versus official beam-1024, not reproduction of beam results. Smoke
replay/checkpoint before panel. Also measure capped search at matched
proposal counts separately if needed. No suffix, oracle, or witness appears
in policies' inputs.

Select 32 parents from checkpoint solved first 634 MS training roots with
verified stored path and distinct canonicalization, stratified across
stored path length (quartile). Create one simple symmetry control and
3 fresh Nielsen-generator automorphism images per parent. Use deterministic
sampling of 1--3 elementary automorphism compositions; accept only roots
within native 24/relator cap, matched total input length (+/- 4 letters),
distinct canonicalization and not exact/canonically present in released
AC19_extended or AC1M. Independently replay a transported elementary
certificate from each accepted image. Accept no image based on policy
performance. If fewer than three available, report actual denominators and
candidate refusals. Unrelated controls from other checkpoint-certified
parents matched by word length and stored S-witness length, report
overlap (not claimed as independent heldout). All roots are AC-trivial;
training ancestry is not available for the released dataset, so fresh
exact/canonical state exclusion is not a family-level holdout guarantee.

Record actual native S-action counts, elementary witness lengths (defined
as deterministic expansion into inversion, right relator multiplication,
and single-letter conjugation), and successful native/independent replay.
No claims of matched *minimal* elementary horizon; record total word
length, witness effort, max word length and matched classical bounded
search where tractable. Native S horizon stays fixed; native noops counted.
For each failed rollout inspect fixed timesteps 25, 75, 125; compare
with state from uniformly sampled legal native-action random walk on same
input at same timestep; report length strata and exact residual horizon.
A bounded independent substitution search certifies short suffixes when
found, but non-finding is unknown. Use at most 64 failed rollout sample
pairs chosen uniformly before suffix audit; within each state bounded
200 expansions, maximum 3 substitution steps, replay proof for every
success. Compare native longest/success counts only, not claim intrinsic
unlearnability.

Only proceed to training or large beam search if outcome suggests a
specific discriminating follow-up; this panel covers pitches 1 and 3.

## Implementation deviations before panel inference

- D-171: checkpoint stored solve-data shape (157217,96), versus 156762
  released dataset lines. Restore exact saved shape, never truncate/pad.
  First 634 released MS roots identical to first AC19_extended rows.
- D-172: preliminary independent scalar assumed minimum cyclic rotation,
  whereas pinned native padded Booth function may retain a different rotation;
  this changes the next packed index. Independent scalar now mirrors the
  pinned native orientation; mathematical witness validation uses ordinary
  free-group operations and canonical overlap uses true minrotation. Native
  and corrected independent replay each verify all 607 first-634 marked
  solved checkpoint paths (initial scalar mismatch was 255 paths).
- First local smoke: two marked MS roots, 16 native stochastic attempts
  each, all verified. Only panel generation retried (a control conjugation
  direction typo detected by exact replay and native orientation issue);
  no panel scores observed before corrective changes.
- Fixed panel 183 roots: 32 parents, 32 symmetry controls, 32 unrelated
  matched train roots, 87 automorphic images instead of 96. Exclusions
  among candidate sequences: 684 exact/canonical seen, 376 total length
  mismatch, 115 per-relator cap. No candidate selected based on policy.
  Native stored witness lengths are separately recorded from expanded
  elementary witness lengths. Elementarily transported image proofs
  are uncapped certificates; native substitution realizability at horizon
  is not thereby guaranteed.
- Local CPU exact pinned JAX/Flax/Orbax restored bytes exported via Flax
  serialization; cluster JAX/Flax/distrax same versions but wheelhouse
  NumPy2.4.2 differs from local2.1.3 and transitive dependencies differ.
  All primary treatment comparisons run on one backend, with independent
  per-transition integer parity. Cross-host fixed logits/probs are
  separately audited. The exported weights and panel SHA-256 are
  b6df2167709c5e777e4ec9d3d7a22e1ff8067bf21dd931c5d0d93621d2bd1e44
  and dec83317f9024dc403e6fc9dc61467730b47bba6f5a1399c7955818ecbbb0f41.
  Job 2963476 submitted to def-zhijing, debug, 192 CPU node. Unique remote
  scratch /scratch/memoozd/rrl/ac-transport-20261128.

## Conditional branching follow-up, registered before results

If the independent suffix audit identifies at least 7 of the 64 sampled
failed-policy snapshots with verified <=3-step suffixes, then compare
policy-only continuation from *all* those preselected snapshot pairs
(including no-certified-suffix cases, no oracle-based selection) with
fresh policy-only root restarts under the same remaining native proposal
horizon (125/75/25, determined by captured depth). Use 16 independent
paired attempts per condition, common seeds and same frozen parameters,
unchanged verifier. Count actual active proposals and padded slots;
prefix-generation cost for snapshot branch is additional historical
cost and separately reported. This is a search-time continuation audit,
not a trained capability claim. If insufficient certified states, this
follow-up doesn't address a compelling observed signal and is not run.

## Registered follow-up: factorized nuisance symmetries and difficulty match

Initial panel showed exactly 512/512 parent successes but 418/512 combined
symmetry successes, even though combined symmetry is merely relator
swap/inversion/rotation (short independently witnessed equivalence).
Automorphic images had 1273/1392 successes and more total input letters,
longer elementary witnesses. Fixed primary question: which nuisance
operation induces the gap, and does the gap disappear with individual
rotations or inversions? Fixed confound check for the image comparison:
match each image to a distinct-other-parent marked/verified train root by
total length and elementary witness length; record residual mismatches
and explicitly do not claim held-out controls. These controls are selected
by offline witness counts only, never policy scores. Follow-up uses same
32 parent inputs, independently apply swap, inverse relator 0, inverse
relator 1, rotate relator 0, rotate relator 1, individually. No other
variant selection. Deduplicate exact no-change variants but record
their existing parent score. Each new input uses same 16 rollout RNGs
and 150-substitution horizon, native policy and unchanged verifier.
Correctness certificates come from parent elementary replay, not
provided to the network. This is an explanatory follow-up, not more
seeds. Suffix audit showed 0/64 policy and 0/64 random snapshots with
certified <=3-step completion; pre-registered branching threshold not met.

The initial independent audit's 3-step/200-expansion ceiling provides
no witnessed short opportunities. A second **budget-sensitivity diagnostic**
is registered: use the exact same 64 frozen policy/random snapshot pairs,
deterministic length-prioritized best-first search, at most 2000 expansions
and <=12 native substitution steps (still inside residual horizon).
A success produces an independently replayed elementary witness; failure
remains unknown. This tests whether observed failures are merely outside
the original extremely local 3-step probe, not statistical redundancy.
Only if at least seven policy snapshots have certified suffixes under
this stronger diagnostic, run the predeclared branching-vs-restart
comparison (use <=12-step certificate as threshold in this budget check).

One fresh automorphic image of MS root 609 had 0/16 successes. To avoid
conflating mathematical solvability (uncapped elementary witness) with
native bounded accessibility, run independent native-oriented best-first
search on this exact root (cap 24/relator, max horizon 150, max 10,000
expanded states). Report witness if found; non-finding is not impossibility.

Factorized frozen results indicate swap and first-relator inversion—not
cyclic rotation or second-relator inversion—cause the main failures. To
distinguish native action opportunity from learned representation, audit
one-step canonical successor-set equality and mechanically transport the
parents' exact native S-witness along identical canonical intermediate
states for each nuisance variant (no training or inference; offline proof
only). A matching witness guarantees no additional native solution
horizon is required. Non-finding is not impossibility, and a matching
witness does not establish identical full raw observation graphs.

## Primary and explanatory results

All results were retrieved from Trillium, job 2963476 successful (62s)
and 2963481 successful (65s). No training.

| Condition | Roots | Native stochastic successes / attempts | Roots solved at least once |
|---|---:|---:|---:|
| Familiar marked parents | 32 | 512/512 | 32 |
| Unrelated matched, marked train roots | 32 | 511/512 | 32 |
| Fresh automorphic images | 87 | 1273/1392 | 86 |
| Combined nuisance symmetry | 32 | 418/512 | 31 |
| Swap only | 32 | 457/512 | 32 |
| Invert first relator only | 32 | 441/512 | 32 |
| Invert second relator only | 32 | 511/512 | 32 |
| Rotate first only | 32 | 512/512 | 32 |
| Rotate second only | 32 | 512/512 | 32 |
| Image-specific matched train control | 87 | 1364/1392 | 87 |

Parent, original unrelated, image and combined symmetry active native
proposals respectively 7361, 8158, 42723, 25452. Padded proposal slots:
76800/76800/208800/76800. Median successful substitution lengths:
11, 9, 14, 17 respectively. Median successful expanded elementary
witnesses: 116, 85, 165, 220.5. No-op mean in failed images 58.4/150;
combined symmetry 83.4/150. At step125, failed mean total lengths 26.7
and 29.5; these are not reward-determined distances.

Strong **positive** result: genuine mathematical transport is mostly
preserved. Fresh 87 images excluded exact and under canonical
rotation/inversion/order from released AC19_extended and AC1M nevertheless
achieve 91.45% single-attempt solve rate. Parent selection conditions
on known training success, so this is not a held-out task-family claim.
Nuisance combined transformations lose more performance than the
automorphic changes. Factorized comparison localizes the failure:
first-relator inversion and swap, not either cyclic rotation or
second-relator inversion. All 192 nuisance variant roots have exactly
equal canonical one-step successor sets as parents; every one has a
mechanically replayable native S-witness matching the parent's canonical
path, with no more native steps. Therefore the witnessed policy gaps
cannot be attributed to an absence of equally short legal native routes.
They may arise from asymmetry of architecture, data representation or
training; the diagnostic does not isolate which.

Image lengths mean 18.05 vs parent 15.91; deterministic transported
elementary witnesses mean 282.9 vs parent 151.1, a confound. Same-length
image subset 190/208, same-or-shorter 236/256; only one image has
transported elementary witness <=1.2x parent's (16/16). Image success
vs log elementary witness effort Pearson r=-0.505, vs root word length
r=-0.333, exploratory. By raw sampled automorphism composition count:
1 step 64/64, 2 steps 218/240, 3 steps 991/1088 (some steps cancel;
not minimal composition length). Image-specific controls match mean
length 18.0345 and witness 283.52 (74 distinct train controls reused
among 87) and achieve 98.0% vs 91.45% images; witness cost is an upper
bound, not comparable minimal native complexity. Training familiarity
also differs. Primary unrelated controls reuse 28 distinct train roots.
The one 0/16 image (parent609, index151) has an uncapped elementary
proof but 10,000-expansion native-oriented classical bounded search
also did not find a path; its bounded native reachability remains unknown.
No claim of impossibility.

Cross-platform exact exported weights: local/cluster fixed 8-input
maximum abs logits difference 1.335e-5, probabilities 1.192e-7,
value 7.153e-7. Native JAX transitions in every active trajectory
matched corrected independent scalar replay at every step; successful
solutions additionally independently expand to elementary AC witnesses.
User-facing success rates refer solely to terminal native triviality,
not intermediate length shaping or new theorem claims.

## Failed-state diagnostic

Preselected 64 failed-policy and 64 same-root, same-depth uniform
semantic-action random trajectories. Snapshot depths counts 21/23/20
at 25/75/125 respectively. No <=3-step suffix in either arm within
200-node BFS. Stronger search found 8/64 policy vs 13/64 random
certified suffixes <=12 native steps under 2,000 expansions (policy
115495 expanded nodes and random106217, elapsed12.7s parallel).
These are found suffixes, not exact probabilities or dead-end labels.
The deeper audit meets predeclared conditional threshold of >=7
policy snapshots, so evaluate all 64 fixed snapshot pairs without
using certificate status for selection. This determines whether
the frozen policy can use those states better than restarting
from original root under the same residual proposal budget.

## Conditional branch outcomes

Job 2963486 completed successfully (35s); same released frozen export and
the 64 preselected failure snapshots were used, not certificate-only
selection. Same residual horizon and 16 paired RNG attempts per state.

| Captured depth | Remaining S budget | Branch / attempts | Root restart / attempts |
|---|---:|---:|---:|
| 25 | 125 | 83/336 | 114/336 |
| 75 | 75 | 33/368 | 80/368 |
| 125 | 25 | 14/320 | 33/320 |
| All | mixed | **130/1024** | **227/1024** |
| Descriptive: eight certified <=12-step suffix snapshots | mixed | 24/128 | 33/128 |

77,600 padded native proposal slots per arm. Actual active proposals:
72,819 branch, 66,685 restart; early terminal stopping yields lower
active budget for the more successful restart arm. Branch prefixes were
historically generated by the initial panel, adding at most 4,750
active source-proposal costs before repeated use (4,425 after deduplicating
55 source rollouts). This does not support
a benefit from uniform branching at failed states in this frozen policy,
even in the small certified-opportunity subgroup. Policy states are
shorter than random snapshots on average (26.91 vs 37.75 total relator
letters), but shorter does not mean easier or more useful; the
independent deeper solver succeeds on fewer policy snapshots than
random controls. This is a bounded diagnostic, not a general result
about training on failures.

All active native transitions matched independent scalar on every
run. Successful native paths expanded to elementary moves and were
exactly replayed. Local native JAX replay separately verified all
192 transported nuisance certificates plus 21 deeper suffix certificates
(213/213). Four unit tests passed. Archived scalar audit verified 8,928 policy
attempts, 321,440 active native moves, 6,868 elementary-replayed successes,
430 input primitive witnesses, 151 input native witnesses, 21 suffix
and 192 symmetry certificates.

## Reproduction and artifact provenance

The exact installed Python distributions are archived in
`results/local-pip-freeze.txt` and `results/cluster-pip-freeze.txt`.
Sources: ACSolverX commit 6a12515fe1d95178a483b76d5553266e61122417
(clean local clone /tmp/ac-transport-upstream); checkpoint 1000 from
ppo_checkpoints/610model. Input SHA256:

- AC19_extended.txt d028cd4d54f9204be8b2d811f9b6d428bc2920fa83a0e2143a32ad52f55660c0
- AC1M.txt.gz 39b98e52f2ecb8d13dd628445df36831ba359f8a3be80f45f162bac5cbe7760c
- 1190MS.txt 81323166e956b35e3c816fccdcad3507e7978d6291da13bfda6a45de5763cdf2

All compact panel records, every sampled frozen rollout (gzip),
elementary certificates, independent suffix/transport audits, and
scheduler logs are versioned in results/. Frozen parameter bytes stay
in local /tmp/ac-transport-full/params.msgpack and remote results/
under /scratch/memoozd/rrl/ac-transport-20261128, SHA above;
public upstream checkpoint is not copied into this repository.
The local source prefix checkpoint data is /tmp/ac-transport-full/sd_prefix.npz
for reproducing panel generation. Use `run.py --panel` to create it
from original pinned checkpoint and verify native stored witnesses.
`followup_panel.py` and `branch_panel.py` use these local documented
paths, and exact panels are archived directly. Reproduce frozen batches
from upstream cwd with `run.py --out OUTPUT --weights EXPORTED_PARAMS`;
`--start`, `--end`, and `--horizon` support independent shards.
`verify_results.py` is standalone scalar replay of all archived results
and proofs, requiring no learned model or external datasets. See
`results/verification.txt`.

Conclusions: the existing small published learner demonstrates substantial
mathematical transfer for fresh images, not near-total memorization.
The surprising weakness is orientation/order dependence despite
unchanged canonical mathematical opportunities and equally short
native routes. Some failed states admit a classical short completion,
but the frozen model generally does not benefit from branching there.
Native solver limits, training dataset/familiarity and witness bounds
remain explicit; these results neither refute AC nor establish an
intrinsic limitation of terminal-only RLVR (upstream training uses
shaping and mathematical substitutions).
