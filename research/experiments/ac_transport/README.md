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
