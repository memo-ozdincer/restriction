# Experiment A (Deep Thinking): fixed role-age mean correction FAIL; native cross-age transport unqualified

**No rescue, no calibration escalation.** The fixed training-only age/role mean shift, translation+norm, only norm, pooled-feature shift, norm-matched random and wrong sign all yield exactly the same final outcomes as raw re-entry. On selected progressive64 root2876, at either solved age64/128, **every arm leaves all 64 changed suffix bits wrong at all 129 ticks**. Unchanged input remains exactly correct. Native donor transport is **UNQUALIFIED**: same-age opposite-parity donor fails to control the recipient suffix; unchanged native recall properly restores underlying recipient semantics. This is not a cross-age mean-translation failure under a qualified causal transport interface.

No training, no retuning, no GPU. This contracts the additive common-mode unification hypothesis on this architecture; does not falsify every possible state correction or imply general non-reentrance.

## 1. Authentic frozen re-entry: all arms tie

Three original authenticated models; same heldout IDs, exact per-bit raw baseline masks reproduced bit-for-bit. Settled age=input width W (192 qualified edit-case observations), same role correction from original native training states. Additional fixed age64 W128 rows include exactly qualified denominators; source ordinary only 1/16 correct there.

| Model | Qualified settled edits | Raw exact | Translation | RMS only | Translation+RMS | Pooled shift | Matched random | Wrong sign |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Ordinary64 |72|72|72|72|72|72|72|72|
| Progressive64 |72|71|71|71|71|71|71|71|
| Released progressive400 |48|48|48|48|48|48|48|48|
| **Total** |192|191|191|191|191|191|191|191|

For every arm all192 corresponding unchanged-input no-op traces are exact from tick0 through W; zero unchanged-prefix bit errors in every qualified edit. Across age64 plus settled panels, qualified ordinary75/75, progressive118/120, published96/96 all arms; both aged failed observations are same root2876. All291 qualified unchanged no-op rows are continuously exact (no-op reused across edit positions, not independent trials).

Median settled first-persistent ticks: ordinary61.5 raw vs61.5 translation (norm61.0); progressive24.5 all; public29 all. Across all qualified ages/positions, role translation changes ordinary 2 faster/2 slower, progressive6 faster/2 slower, public0 faster/2 slower; each change ≤1 tick. Norm control alone changes ordinary9 faster/0 slower, progressive7 faster/5 slower (≤2 ticks), public6 faster/0 slower. No meaningful speed gain attributable to age shift. Raw all-bit masks also differ slightly despite tied exact endpoints: translation changes 703/7,888,896 ordinary, 7,230/7,888,896 progressive, 89/1,585,152 public observed edit bits across all ages; these are correlated bits/ticks, not sample counts.

### Selected exceptional root2876: exact negative intervention

All seven arms including translation and translation+norm:
- age64: every one of129 ticks has exactly64 wrong suffix bits (indexes64–127), zero wrong prefix bits;
- age128: identical;
- no transient correct changed word, no partial suffix revision;
- unchanged input remains exact (raw baseline authenticated). Previous fixed early-age16 intervention solves persistently in22 new ticks; modified native restart38. The correction is not fit using this root; there is no outcome-adaptive magnitude/role/age selection.

This is the exact same behavioral hysteresis witness as F49, still unresolved, not evidence that hidden state literally ignores the input or has mathematically absorbing dynamics.

## 2. Training-only drift diagnostic

64 original native official32 training inputs, disjoint from source split validation, same input/position activations at actual16,64,128 ticks. Labels not used for means/scales. Boundary-distance classes exact0..4 from either edge, interior pooled (11 roles); same fixed class mapping at 128/512, no test feature means or row-specific target norm. At512 use fixed age128 fit (explicit extrapolation). Role-wise difference from16→late subtracted at re-entry; RMS ratios estimated from paired training states separately for raw-norm and corrected-norm. Pooled-feature arm is role-agnostic training global mean translation, not instance normalization. Random direction norm matched independently by role, fixed training-time seed.

At age128 (age64 nearly identical):

| Model | h16 RMS | h128 RMS | Norm of role-mean part / paired drift norm | Fit-half cosine median/min | Uncentered drift top1/4/16 energy% | Role-centered drift top1/4/16 energy% |
|---|---:|---:|---:|---:|---:|---:|
| Ordinary64 |.34833|.38713|.2244|.7783 / −.5962|49.13/91.64/98.87|48.79/91.39/98.83|
| Progressive64 |.36093|.36976|.4958|.9158 / .7540|44.02/88.92/98.78|37.20/86.38/98.47|
| Released400 |.08314|.08502|.3439|.9049 / .8470|28.14/77.48/97.99|25.70/75.05/97.82|

Pair drift is indeed low-rank in these fit data (top16 captures~98% energy), **remaining strongly low-rank after removing the role mean**. That does not show a semantically irrelevant axis or a universal mechanism. Drift means mostly reproducible across fit halves for progressive/public; some ordinary role cosines negative. Relative vector magnitude is modest in actual test state (progressive512 translation absolute state delta RMS .003764, public128 .000920, ordinary512 .030447); these are exactly the locked fit-driven corrections, no artificial larger shift to force rescue. Mean transfer only tests this fitted additive nuisance hypothesis, not all high-rank/nonlinear/local repairs.

## 3. Native transport qualification (separate, unqualified)

128-bit first8 specified heldout roots, two suffixes, same-age donor prefix block[0,64) or donor16→recipient128, actual recipient input recall fixed. Equal-parity donor alters two earlier bits; opposite donor one earlier bit. Every model each suffix:
- equal-parity same-age donor8/8 final exact suffix;
- opposite same-age donor0/8 final donor-conditioned exact,8/8 recipient-conditioned exact;
- no example ever reaches fully opposite donor-conditioned suffix at any tick, although some donor bits transiently appear;
- all cross-age role-translation, norm, pooled, matched random, wrong-sign final results identical donor0/recipient8 for opposite; no qualified comparison because same-age can't control native semantics.

Thus recall can enforce actual input despite inconsistent hidden transplant; weakening recall to manufacture a donor path would change environment. The registered donor≥6/8 positive control fails for both suffixes in all three models. Not an argument that hidden alignment is impossible generally, and not a negative common-mode result for qualified native interchange. Natural input-change re-entry above remains independent and fully qualified.

## 4. Resources and artifacts

Job3014988, def-zhijing compute, 1m29s ×192 allocated CPUs =4.747 CPU-hours (64/16/16-thread workers, actual wall72.16/65.35/63.55s), maxRSS2,182,124 KiB; no training/GPU. Ordinary/progressive each recurrent81,264,640 node-ticks, head78,120,960, projection14,336; public recurrent20,447,232, head19,286,016, projection10,240. Fit forward costs included. All official source/data/checkpoint and previous raw artifacts verified SHA256 before submission, baseline no-op and edit raw masks asserted exact. uv pinned source CPU torch2.14.1 interpreter. All fit arrays/IDs/role means/scales/spectra, heldout bit-level masks per arm/tick, donor suffix masks, exact summaries and hashes retained (~1.4MiB compact). The old reset traces are authenticated inputs, not recomputed cost for each arm.

**Decision:** Experiment A DT additive role/age mean rescue FAIL. Same-age native donor transport UNQUALIFIED. No more calibration tricks/training from these data; common-mode hypothesis contracts, dynamic computation direction remains distinct and does not require an identified universal nuisance coordinate.
