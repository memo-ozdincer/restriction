# Exact replay results: optimizer momentum can create and destroy computation

All three registered intervals completed. Historical same-42 575→600 and
independent-42 550→600 replay matches **every captured state hash bit for
bit**, including the intermediate independent-42 575 capture. Each
comparison includes float32 parameters, Adam m/v and all five RNG states.
No arithmetic mismatch; maximum parameter error exactly zero. Immediate
same-42 600→620 starts from the identical archived state and is a new
20-update continuation, not historical verification.

## Fresh endpoint checks

Exact success percentages on independent 512-board banks never used in
training or in selecting the historical captures. Sampled counts shown
in parentheses. All inference unperturbed, matching tick count.

| Interval | Fresh depth2 length4–6 /18 | Depth2 length7–9 /32 | Depth3 length3–4 /18 | Depth4 length1–2 /12 |
|---|---|---|---|---|
| Same42 acquisition 575→600 | 50.14→99.87 (252→511/512) | 50.00→99.78 (246→512/512) | 37.72→99.77 (200→511/512) | 62.63→97.48 (316→498/512) |
| Independent42 loss 550→600 | 99.18→24.29 (506→125/512) | 49.99→25.00 (246→126/512) | 77.73→12.46 (392→49/512) | 92.70→7.81 (475→36/512) |
| Same42 immediate continuation 600→620 | 99.87→24.95 (511→127/512) | 99.78→25.00 (512→126/512) | 99.77→12.58 (511→49/512) | 97.48→7.17 (498→31/512) |

Independent-noise seed42's peak is thus a real out-of-distribution
procedure, not a peculiarity of the earlier evaluation bank. It does not
extrapolate as far as the snapshot seed42 final policy in this selected
comparison, particularly very long lengths. Its local causal propagation
marker is absent throughout this interval. Native six-tick performance
remains ~99.7–99.95% in all three intervals despite enormous changes on
longer problems.

## Acquisition and loss under zero current gradient

For each update we independently computed a hypothetical Adam step from
the exact pre-update parameter/moment state with zero current gradient.
This never affected the actual trajectory. On all zero-gradient updates
its step exactly equals the realized step (residual norm zero).

| Interval | Zero current gradient | Zero but actual parameter displacement | Nonzero updates | Training success |
|---|---:|---:|---:|---:|
| Acquisition | 20/25 | 20/20 | 5 | 2393/2400 |
| Independent loss | 41/50 | 41/41 | 9 | 4791/4800 |
| Immediate continuation | 12/20 | 12/12 | 8 | 1910/1920 |

During the acquisition interval, 77.45% of the sum of actual parameter
step norms comes from zero-current-gradient updates; the analogous
fraction is 76.36% in independent loss and 57.32% in immediate
continuation. These fractions are path lengths, not net parameter
displacement or additive causal importance.

### Same-42 acquisition

The selected read-only evaluation bank here contains 64 original long
boards; fresh64 independently sampled bank follows the same pattern.
The local reusable mark is the mechanism team's donor-conditioned causal
pulse signature at tick18. All gradients and parameter-step norms below
are measured before/after the actual specified update.

| Update | Long18 exact | Native6 | Mark? | Current gradient norm | Actual step norm |
|---|---:|---:|---|---:|---:|
| 575 (fork) | 50.12% | 99.70% | No | — | — |
| 576 | 72.30% | 99.89% | No | 1.51080 | .02487 |
| 577 | 96.80% | 99.92% | No | **0** | .02241 |
| 578 | 27.66% | 99.91% | No | **0** | .02019 |
| 586 | 25.03% | 99.85% | No | 1.61407 | .01307 |
| 591 | 29.65% | 99.88% | No | **0** | .00776 |
| 592 | 45.81% | 99.87% | **Yes** | **0** | .00699 |
| 593 | 99.79% | 99.86% | **Yes** | **0** | .00630 |
| 597 | 99.73% | 99.77% | Yes | **0** | .00415 |
| 598 | 99.82% | 99.79% | Yes | .54892 | .00326 |
| 600 | 99.87% | 99.82% | Yes | **0** | .00265 |

Update586 was the last nonzero-gradient update before the stable local
mark appeared at592 and near-perfect long18 success at593. All eleven
updates587–597 had **exactly zero current gradient**. At592 the
target-conditioned cut-state difference jumps from 1.59 to 5.65 in norm,
and cross-board causal pulse separation jumps from near-zero at591 to
0.85, then 0.98 at593. The mark persists through600. This is particularly
strong evidence that continued Adam momentum drift, not new training
information sampled during those eleven batches, causes the immediate
transition. Prior nonzero gradients created the momentum; it would be
wrong to conclude that training gradients were irrelevant to acquiring
the capability in the first place.

### Independent-42 loss

This checkpoint has excellent fresh long18 and depth4 performance
without shared donors. At update551 a **zero-gradient** step of norm
.00589 drops historical long18 from 99.49% to50.22%, fresh64 from99.65%
to49.78%; native6 remains99.94%. Repeatedly the capability briefly
reappears during momentum-only intervals (560/561, 583/584/585, 593),
then disappears again. The isolated donor-conditioned reusable mark
never passes the registered threshold, suggesting a different mechanism
or the limitations of the marker. The last-step collapse to24.16% at600
does include a nonzero gradient, but multiple earlier losses are clearly
zero-gradient displacement. E.g. at594→595 both current gradients are
zero and long18 falls 88.66→49.23%.

### Immediate loss of the exceptional shared-snapshot computation

Same-42 at600 solves all fresh test families near-perfectly. With exact
optimizer carry, it loses that capability within eight further updates:

| Update | Long18 exact | Native6 | Mark? | Current gradient norm |
|---|---:|---:|---|---:|
| 600 | 99.87% | 99.82% | Yes | — |
| 605 | 99.87% | 99.87% | Yes | 0 |
| 606 | 99.87% | 99.88% | No | .17917 |
| 607 | 94.57% | 99.90% | No | .33156 |
| 608 | 49.52% | 99.91% | Yes | **0** |
| 609 | 44.56% | 99.91% | Yes | **0** |
| 610 | 41.58% | 99.92% | No | **0** |
| 611 | 23.53% | 99.92% | No | .42400 |
| 620 | 24.95% | 99.91% | No | 1.09820 |

The marker spuriously passes at608/609 despite weak full-task performance:
this is evidence that capability cannot be reduced to the coarse binary
marker alone. The native task's verifier rewards neither preservation nor
destruction of this extrapolative mechanism. The exact intervening
momentum-only transitions establish local causality of the optimizer step;
the experiment does not establish a general optimizer remedy. The separate
matched optimizer-state retention intervention is needed for that question.

## Conclusion

This changes the original story: **discovery and destruction can occur
without any fresh gradient signal during the decisive update**. A highly
competent native policy can continue to travel through qualitatively
different long-computation regimes, with tiny Adam displacements producing
near-discontinuous large-scale changes. Noise and stochastic donor
assignment influence where the trajectory travels, whereas the decisive
transition need not be a fresh rewarded action. This is specific to our
small recurrent corridor experiment, fixed task distribution, optimizer
and selected trajectories. No claim about universal RLVR algorithmic
retention or generic snapshot superiority follows.

No additional training beyond the preregistered exact short replay and
20-update continuation. Full per-step parameter, gradient, moment,
state-hash, marker and verification artifacts are in results/*.json.
