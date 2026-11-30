# Catch transient general computation without long-task validation

## Registered question before computing selection scores

The snapshot capture archive stores every 25th update from 100–600 for
71 trajectories. Forty captures scored ≥90% fresh-long18 in an earlier
audit, often disappearing by the next checkpoint. Can a prospective
checkpointing rule on **same distribution** problems catch such regimes,
without evaluating long boards, labels for algorithms or OOD performance?

Use all base mode/seed trajectories (7 modes × 8 seeds 42–49; 56 total),
plus 15 same-initialization offset trajectories reported separately if
available. Rules are frozen now, before scores are computed. Seeds42–45
are the exploratory cohort, 46–49 are a separate confirmation cohort;
none of the rules are tuned on either. The old timeline has already been
seen at aggregate level, so do not describe confirmation as previously
untouched by the project. Independent new OOD boards are essential.

**Phase A**: evaluate only fresh length1–2 depth2 boards (seed 192001,
64 boards; native task distribution) at matched clean recurrent ticks
6, 9, 12, 18, 32. Exact terminal probability is computed by enumerating
all four complete leaf trajectories with the original primitive verifier
and summing probabilities of verified paths, not by rewarding junctions.
Store scores and select best-so-far (max score; ties earliest) for:

- native6: mean terminal probability at native six ticks.
- robust: mean per-board minimum complete terminal probability across all
  five tick budgets (tests clock-independent native computation).
- robust-coast5: same robustness score, minimized per board over original
  state and a hypothetical five zero-gradient Adam calls (exact saved
  moments, step counter, no new tasks/reward). Score uses no long tasks.
- robust-first: first checkpoint with native6≥.97 and robust≥.90. If no
  crossing, fallback final. Tests online one-shot capture, unlike max
  selection. Every rule can be implemented online without future
  checkpoint knowledge.
- final: historical last checkpoint.
- random: uniform checkpoint index using fixed run-name-hashed seed.
  Includes entire capture set (even update100); not conditioned on success.

The primary hypothesis is robust > native6 on subsequent independent long
evaluation, secondary robust-coast5 against robust, and robust-first for
early stopping. Additional compute is explicitly diagnostic inference;
none is free. Record actual total valid and padded recurrent node-ticks.
Selector has access only to saved weights, Adam states, update count,
native board generator and terminal verifier; implementation never reads
archived long scores. Write complete selection artifact and SHA256 before
Phase B is started.

**Phase B**: load saved choices only, validate source/checkpoint hashes and
perform frozen ordinary evaluation on fresh independently seeded long
(4–6) / giant (7–9) / deeper (depth3,3–4) board sets; no choice may be
changed. Evaluate 18 / 32 / 18 ticks respectively, and native six as
retention check. Include per-decision conditional correctness and
full terminal probability. For missed-peak analysis, additionally evaluate
every available capture on the SAME fresh long18 bank after Phase A
selection; compute best as explanatory oracle upper bound, never a
deployable selector. Report selected mean, count ≥90%, oracle-capture rate
among trajectories with any ≥90%, and earlier-vs-later paired differences.
Offset cohort separately; not independent seeds.

Preregistered failure: native robustness may simply correlate with native
quality, penalize useful nonmonotonic computation, or select already
specialized policies. If robust/robust-coast do not beat native6 or final
on independent confirmation long tasks, report; do not tune thresholds
or depths on those outcomes. No training. No remote submission.
