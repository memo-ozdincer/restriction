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
