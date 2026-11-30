# Internal stochastic computation: first aggressive follow-up

User: "Oh my god some of these results are incredible. Lets follow up aggressively on #1. Send as many subagents as you like. ssh trillium-cpu is available. Do this now, make sure you are communicating with the subagents"

User: "some of the followups should be just applying it to other scenarios, perhaps even to more established RL problems"

The motivating result is [original corridor](experiments/internal_computation_panel/README.md)
internal-noise training improves extra-computation extrapolation, not
native six-tick performance. [Research program](INTERNAL_NOISE_RESEARCH_PROGRAM_2026-11-30.md).
Three agents implemented and independently audited mechanism and cross-domain
tests; root also implemented exact continuation and larger arithmetic probes.
No claim of novelty; the supervised NCA and recurrent extrapolation
literature in the program is especially relevant.

## Evidence matrix

| Question | Outcome | Source |
|---|---|---|
| Does original gain reproduce? | Exact paired original weights/results; 61.7→92.5% longer18 | [wave1](experiments/noise_aggressive_panel/README.md) |
| Is it just action exploration? | Exact behavior-matched clean-Jacobian surrogate ~62.3%, all-noise92.5%; estimator caveat | [localization](experiments/noise_localization/README.md) |
| Are out-of-range tanh values necessary? | No; clipped89.1%, preactivation91.7% longer18 | [wave1](experiments/noise_aggressive_panel/README.md) |
| Is independent noise necessary? | Shared across rollouts64.2% vs all92.5%; correlation/credit attribution unresolved | [localization](experiments/noise_localization/README.md) |
| Persistent long-run computation? | Noise42 ~99.1% at128 fresh long ticks vs fixed25.0%; heterogeneous seeds | [frozen dynamics](experiments/noise_frozen_dynamics/README.md) |
| Mechanistic transport? | Snapshot42 one-shot latent pulse persists without external goal; noise42 needs sustained goal; distinct mechanisms | [frozen dynamics](experiments/noise_frozen_dynamics/README.md) |
| Is fragility caused solely by Adam restart? | No. Historical weights exact; retained optimizer also loses; 5 zero-gradient momentum updates erase seed42 98.2→25.0% | [retention](experiments/noise_retention/README.md) |
| Cross-domain arithmetic | Training five-bit six ticks; 256-bit 512 ticks noise .3 512/512 vs ordinary364/512, full-propagate432/512 vs258/512 | [wave2 and plot](experiments/noise_cross_domain_panel/README.md) |
| Actual carry computation? | Faster durable discrimination of generated carry at intermediate cells; override / reset composition much faster but not perfect | [mechanism](experiments/noise_arithmetic_extrapolation/README.md) |
| Real multi-action sliding tile | No robust benefit; additional thinking generally harms | [wave2](experiments/noise_cross_domain_panel/README.md) |
| Actual Lights Out rules | Some native improvements but matched control stronger; no generalized parity algorithm | [exhaustive audit](experiments/noise_lights_out/README.md) |
| Native push-Sokoban | No meaningful native improvement; mixed extra-tick outcomes | [retry](experiments/noise_sokoban_retry/README.md) |
| Full addition baseline | All four structured-dataset learners choose constant sums; curriculum yields only one competent seed | [qualification](experiments/noise_full_addition/README.md), [curriculum](experiments/noise_addition_curriculum/README.md) |

## What is actually supported

Strong evidence for *length extrapolation of learned recurrent computation*
on corridor and final-carry arithmetic tasks under terminal-only RL.
The best arithmetic result is across all four paired seeds on balanced
width256 tasks. Hard full-boundary propagation remains deficient in some
seeds; no claim of full addition from carry-only results. Training and
test-time compute must be explicitly distinguished. Other tasks are
negative or mixed; not a universal benefit, especially when multi-object
coordination or temporal planning matters.

Sustained signal propagation and algorithmic persistence can be different
from revisability and one-shot latent memory. Noise-trained procedures
may be fragile under further updates; even residual optimizer motion can
destroy a capability independently of any new reward/gradient. This is
a concrete instance of failure to retain value from successful experience.

Experiments are small NumPy learners, not upstream DRC, full Boxoban,
or language-model RLVR. The established puzzle tests use exact game rules
but simplified distributions/interfaces. No additional experiments
should merely repeat the same outcome with more seeds; use results to
identify discriminating questions.

## Full-word addition: strongest result of this round

The selected historical seed43 (one of four curriculum-qualified base
attempts, the other three failed) was exactly reconstructed including
Adam moments. From that one competent five-bit checkpoint, three paired
continuation streams compared ordinary, .1/.3 hidden perturbation and
.3-calibrated logit noise. All receive only exact whole-word terminal
reward and train on widths1–5, six ticks.

On uniform width32 at64 ticks ordinary mean exact0.06% (1/1536 sampled),
noise .3 99.88% (1536/1536), logit87.57% (1345/1536). Independent replay
of 144 evaluation panels matches. Frozen afterward, all twelve policies
are evaluated on new 64/128/256-bit banks without tuning:

| Width (2w inference ticks) | Fixed | Noise .1 | Noise .3 | Logit |
|---|---:|---:|---:|---:|
| 64 | ~0% | ~0% | 99.76% | 70.31% |
| 128 | ~0% | ~0% | 99.52% | 50.52% |
| 256 | ~0% | ~0% | 99.04% | 29.69% |

Noise .3 greedy 192/192 at256 (three policies on same 64 fresh words),
sampled also192/192. All 257 output bits verified by independent
big-integer sum and ripple. At 512 ticks full-width propagation
stress noise .3 75.9% vs ordinary88.4%; at1024 improves93.58% vs
ordinary88.42%. Balanced stress at1024 noise .3 98.37%.
Ordinary can already propagate on homogeneous inputs; broad
mixed carry/overwrite local computations are the critical distinction,
and logit noise also helps considerably. No claim of exclusive
hidden-state mechanism. See [full report](experiments/noise_addition_selected/RESULTS.md)
and [plot](experiments/noise_addition_selected/whole_word_extrapolation.png).

All four Slurm submissions resolved: 2978483 50s exit0, 2978499
50s exit1 (Sokoban startup only), 2978506 84s exit0 corrected
Sokoban, 2978523 39s exit0 selected addition. 132 completed remote
training continuation records plus eight local ordinary qualification
records, plus numerous frozen audits; no large model training.
All source checkpoints, hashes, implementation and compact results
archived. No further runs launched.
