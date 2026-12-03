# Failure-only exclusion: access is not acquisition, but can enable native learning

## 1. Exact sampler and measured frozen gate

[Registered PLAN](PLAN.md). Actual failed terminal-RL seed43 source (independent43 previous wave), p1 mastered, p2 nonidentity terminal signal disappeared while head3 retained ~72% correct local addresses. A complete deterministic failed answer conveys no new terminal information when repeated. Within each root, exclude only verified failed complete leaves (NOT prefixes, NOT correct outputs). Positive-mass prefix trie computes exact conditional probabilities and row marginals; no full output enumeration in sampler. Two independent64-draw histories (128 proposals), n6 action universe46,656; each history excludes ≤64 leaves (<.14%). All-outcome exclusion comparison suppresses correct repeats too. No new weights/partial reward, target only consulted after full proposal. Long-double subtree and marginal positive combinations avoid subtractive loss of mass near saturation. [Primary precedents](PLAN.md) stochastic beams and incremental unique sampling, known; no novelty claim.

Independent explicit enumeration verified1,800 n3 conditionals across near-saturated logits up to stress100, actual inverse-CDF selected sequence, exact marginal derivative and finite differences. Parent independent full mass audit of all65,536 n4/n6 conditional histories also matches log mass within1.4e-14. No oracle enumeration in training.

|Frozen n6 gate, 128 roots ×128 p2 proposals|Actual nonidentity success|Roots reached|Repeated failed proposals|Average unique outcomes/64 history|p1 successes /16,384|
|---|---:|---:|---:|---:|---:|
|Ordinary T1|0|0|15,273|1.39|16,377|
|Ordinary T4|0|0|14,347|5.21|15,183|
|Failure-only|25|2|0|60.96|16,378|
|All-outcome|3|2|0|64.00|256|

Correct repeats amplify observed successes after discovering the first correct answer; root-reached counts are the meaningful access metric, not claim25 distinct answers. The same two n6 roots reached in all-outcome arm; failure-only preserves successful capability behavior. n4 diagnostic819 nonidentity successes19 roots (ordinary/T4 zero), but no n4 training because fractional enumeration much larger. n6 gate passes fixed minimum4 hits across2 roots. Actual difficult target root48 first reached at draw45: base native complete answer p=3.40e-22, allowed mass2.59e-21, conditional probability.1316; later draw124 same true answer has conditional p=.6186. Native policy had not learned to assign it meaningful probability, but exact sampler exposes it. Root54 p6.61e-26, conditional p=.0417 when first discovered draw59. Actual sequences, complete failure sets, true input/output and exact conditional masses saved [raw_witness.json](raw_witness.json). The sampler charges every candidate verifier and all traversal work.

## 2. Initial training: exact cumulative reward conditional policy

Each arm500 updates B16, both p1/p2 root tasks,128 proposals per task (2,048,000 total). Exact per-candidate conditional score derivative ∇log q_F = onehot(a)-conditional marginals; when optimizing cumulative successes across a dependent exclusion history, earlier action credit uses return-to-go. Independent other64-draw history yields valid action-independent baseline at corresponding step. Fixed global1/64 scale on return-to-go difference; not an unbiased gradient of original unconditioned one-answer objective. Ordinary-exact and all-exact use same estimator; additional strong controls use original group-normalized own terminal rewards. Same data, uniforms, initialization except explicit reset/pristine comparator, optimizer, all complete-map terminal labels only. No test training. All eval unconditioned native greedy.

## 3. Followup: exact native objective versus practically biased estimator

[IS_PLAN](IS_PLAN.md): for any past failure set F, q_F(a)=p(a)/Z_F on allowed. Since all excluded have zero reward, E_q[Z_F R(a) ∇log p(a)] = ∇ E_p[R(a)]. This is exact original terminal expectation gradient for any history, with stop-gradient importance mass Z_F, no need for earlier-action return-to-go. Independently verified finite identity300 cases incl near saturation. Compare failure-IS, plain ordinary-IS REINFORCE, and conditional-score GRPO using each candidate's own standardized terminal reward (explicitly **biased** for both native expected reward and cumulative sequential objective). Same500 updates and streams.

|Arm|p1 n64 cycle/random|p2 n4 cycle/random/pair|p2 n6 cycle/random/pair|p2 n16 cycle/random/pair|p2 n64 cycle/random/pair|Actual nonidentity p2 successes|
|---|---|---|---|---|---|---:|
|ordinary|128/128|0/43/0|0/19/0|0/0/0|0/0/0|0|
|T4|128/128|0/43/0|0/21/0|0/0/0|0/0/0|0|
|pristine|128/128|0/2/0|0/0/0|0/0/0|0/0/0|4|
|reset|128/128|128/128/128|128/128/128|127/128/125|110/103/107|720,804|
|ordinary-exact|128/128|0/44/0|0/21/0|0/0/0|0/0/0|0|
|all-exact|2/11|0/0/0|0/0/0|0/0/0|0/0/0|22|
|failure-exact|119/117|112/122/109|97/106/91|21/28/14|0/0/0|543,550|
|ordinary-IS|128/128|0/44/0|0/20/0|0/0/0|0/0/0|0|
|failure-IS|128/128|0/45/0|0/20/0|0/0/0|0/0/0|958|
|failure-GRPO|128/128|128/128/128|128/128/128|123/123/123|50/44/26|759,920|

All heldout denominators128. **Specific native learning consequence**: failure-only exact cumulative return recovers substantial n6 competence (97/106 and91 changed pairs) vs zero cycle ordinary/T4/ordinary-exact/all-exact/pristine; conditional-score GRPO improves n6 to128/128 all groups, n16 to123/128 each, n64 some exact, p1 retained perfect every width. No reset needed in these arms. Nonetheless strict overall gate fails because targeted output restart remains substantially stronger at n64, and failure-exact fails primary n6 threshold. No blanket method superiority, no uniqueness or generality claim.

### Actual first signal, same target but ~14 orders of magnitude difference

Both failure-IS and failure-GRPO get first nonidentity terminal success at *the same* update35, root4, correct output [0,2,5,3,4,1], after56 earlier failed attempts in their respective independent histories (draw120 vs56). Exactly ONE verified p2 success in whole batch, p1 all2048 complete outputs verified, no p1 mixed. Existing model state trajectories differ slightly under preceding estimator, not identical logits. Native IS **larger** actual correct event importance mass7.1317e-14, conditional GRPO's corresponding Z only3.3476e-16. Yet IS gradient norm4.257e-17 vs GRPO .0056699, ratio1.33e14. This is concrete evidence that access to a verified correct sample does not guarantee consequential native reward gradient. The unbiased native estimator must weight it according to almost absent original policy probability; changing sampling condition/advantage semantics produces a useful update. No renormalization of IS weights.

Across500 updates IS observes958 nonidentity exact successes but total native importance mass8.403e-13; no n6 cycle acquisition. exp(logmass) zero-underflow count0, but342 nonzero p2 gradient components cast to float32 zero at various updates. The first actual useful event is representable (4e-17) yet far below Adam epsilon; cannot attribute failure to exponent underflow. Earlier p1/no-op success gradients dominate. Native original expected reward is incredibly small, unbiased estimation doesn't magically enlarge it.

Conditional GRPO sees first50 one nonidentity success, next50 2,736, next50 81,958, next50 95,522; expected native nonidentity q averaged5.35e-21→.001764→.5483→.9099, endpoint last50 ~.9970. It genuinely learns native outputs from sparse terminal successes, not just conditional search. Cumulative exact arm slower: first50 none, next50 247, next50 1,539, next50 7,500, next50 65,224. At actual cumulative snapshot99 it assigns positive advantage to61 failed proposals and negative to1 successful proposal, as intended for cumulative search reward because earlier failures alter future support. Conditional own-terminal GRPO never assigns positive own advantage to a verified failure. This is a useful discriminator, not proof that one gradient detail solely caused difference.

## Accounting and verification

First job3012614 def-zhijing, tri0069, 28s successful; IS followup3012631 tri0193,24s successful. CPU only, one thread per branch. All 14,336,000 +6,144,000 actual training complete outputs independently replayed against scalar matrix-power verifier; all reported row labels and rewards match. No repeated failures in either conditional method; no repeats of any outcome in all-exact. Ordinary/T4 has ~936k–949k repeated failed outputs out of2.048M proposals. Conditional sampler's extra trie work charged: failure-exact2,992,094 subtree recomputes and ~1.22s sampler, all-exact14,336,000 and4.54s, ordinary-exact0 and.343s; failure-IS6,778,485 and2.31s, failure-GRPO1,465,261 and.770s (wall all train+eval3.07/6.39/2.19/4.20/2.66s respectively). Categorical row draws same 12,288,000 per arm. Independent full n6 complete-distribution explicit audit512 draws initial and512 followup on actual stored logits/marginals/actions, plus every snapshot score gradient and all heldout evaluations. All matched source, roots, uniforms digests archived. Exact objective distinction documented; no claim conditional sampler cheaper than ordinary in wall time.


## 4. Native likelihood deployability discriminator

[Registered DEPLOY_PLAN](DEPLOY_PLAN.md), job3012651 completed21s. Fixed same source, roots/uniforms and full 2,048,000 physical proposals. Failure-conditioned sampler, but ordinary native log-prob score applied without conditional normalizer derivative or importance correction. Native-GRPO uses ordinary group-relative own terminal reward; native-success-ML uses indicator reward only, same fixed denominator physical proposals. Both are not unbiased native mean-success objective estimators; success-only uses only actual verified sampled outputs, not supplied labels.

|Arm|p1 all widths|p2 n6 cycle/random/pair|p2 n16 cycle/random/pair|p2 n64 cycle/random/pair|Actual nonidentity p2 successes|
|---|---|---|---|---|---:|
|failure-GRPO|128/128 each|128/128/128|123/123/123|50/44/26|759,920|
|failure-native-GRPO|128/128 each|127/128/127|121/122/119|29/27/24|750,184|
|failure-success-ML|128/128 each|127/128/127|120/123/121|25/25/17|694,784|
|reset|128/128 each|128/128/128|127/128/125|110/103/107|720,804|

The computationally easier native score and simple successful-sample likelihood both acquire the previously inaccessible local primitive, so exact conditional-normalizer derivative **not necessary for acquisition in this task**. Both worse at wider native generalization than exact conditional-score arm (which itself is inferior to targeted reset). Distinguish practical native training loss from original unbiased expected-reward estimator, which failed. Known successful-sample/reward-weighted likelihood methods directly adjacent to [Guu et al., 2017](https://arxiv.org/abs/1704.07926), [Peters and Schaal, 2007](https://is.mpg.de/publications/peters_piisadprl_2007). No generic novelty.

### Success-conditional theorem and precise limit

Let S denote all terminal-valid answers for a fixed root; F contains only verified failures. Then q_F(a | S)= [p(a)/Z_F]/[p(S)/Z_F]=p(a | S) because F∩S=∅. Consequently the first success, even under a bounded adaptive failed-only history and conditional on finding one, is drawn from the original policy's success-conditional distribution (integrate over histories and first-hit times; conditional result independent of each). Native score on a successful sample satisfies E[∇log p(a) | S]=∇log p(S), a **per-root log-success objective**, not ∇p(S). This algebra explains why self-generated successful samples can be an informative learning signal even when the unbiased expected-binary-reward gradient is vanishing. The implemented failure-success-ML pooled all sampled successes and normalized by physical-proposal count, so roots with repeated successes have higher weight; it is not equal-root MML. Full uniqueness until first success is also equivalent to all-outcome without replacement—there are no prior successes to exclude. Thus the next consequence is proposal efficiency, not a new sampling algorithm.

## 5. First-success stop: proposal-efficiency consequence

[Registered STOP_PLAN](STOP_PLAN.md), job3013340 def-zhijing debug completed23s tri0003. Same 500 updates ×16 roots ×both tasks (8,000 root occurrences/task), cap128/each, same indexed potential uniform and root stream. Physically stop sampling/verifying at first success (C++ stops; unused padding not generated); two64 histories only if needed. One native likelihood loss per successful root-task, equal weighting **among found root-tasks in a given batch**; unfound skipped (not equal log-success objective across all roots, since chance of finding differs). T4 comparator uses likelihood at T4, not cool-native theorem. Same model forward batch/readout costs and Adam settings. Failure-stop is equivalent to all-outcome without replacement until first success. Known sampling+success-only likelihood combination, no broad method novelty.

|Arm|Actual complete proposals|Successful p2 root occurrences /8000|Nonidentity successful p2 roots|p1 n64 cycle/random|p2 n6 cycle/random/pair|p2 n16 cycle/random/pair|p2 n64 cycle/random/pair|Actual train+eval wall s|
|---|---:|---:|---:|---|---|---|---|---:|
|ordinary-stop|979,405|417|0|128/128|0/19/0|0/0/0|0/0/0|1.919|
|T4-stop|879,149|1,237|820|127/127|121/121/119|67/74/61|0/0/0|1.899|
|failure-stop|228,489|6,368|5,938|128/128|126/127/125|110/121/111|8/3/2|2.240|

**Pass proposal-efficiency gate:** failure-stop achieves n6 126/127/125 and p1 perfect at every width with 228,489 actual verifications instead of 2,048,000 full-budget (8.96× fewer). T4-stop is a stronger new control than earlier T4 full GRPO: it itself learns n6 121/121/119, but uses879,149 proposals (3.85× more) and n16 substantially worse. Ordinary T1 stop remains n6 cycle0 with979,405 proposals. Failure-stop preserves useful p1 and discovers p2 with fewer proposals, but n64 much weaker than full failure-GRPO (50/44/26) and targeted reset (110/103/107). Do not claim broad capability superiority.

Physical p1 attempts8016, p2 220473 for failure-stop: most p1 completed in one. Trie recomputes1,498,847 total; actual row draws1,370,934 and sampler wall .574s. T4-stop5,274,894 row draws, .223s sampler; ordinary-stop5,876,430 row draws, .234s sampler. All arms same neural forward batches/8,000 input-map forwards with two depth readouts, not proportionally fewer neural FLOPs. Actual wall failure-stop2.24s >T4-stop1.90s; no speedup claim on this cheap factorized environment. Value is verifier/proposal budget reduction, and potential application would require costly candidate generation where literal exact failed duplicates actually dominate. No evidence from this toy that LLM proof generation cost follows this ratio; actual prior Lean failure duplicate audit much lower.

## Final decision and preservation

- Keep exact demonstrated access recovery under failure-only conditional sampling, precise gradient-magnitude discriminator and log-success-vs-mean-success theorem.
- Keep native-score/simple self-generated success likelihood acquisition and first-success proposal efficiency as bounded consequences. Do not claim novelty of without-replacement sampling, MML or success-only training, or better native generalization than strong output reset.
- Cull original objective IS rescue as a practical learning method here: it sees correct rewards and still produces vanishing weights/native gradient.
- No new runs, no more scaling. All cluster jobs completed. Full raw actions and sampled outcomes, actual weight checkpoints, compact diagnostic snapshots, independent sampler/gradient/label verifiers and source hashes preserved. No sensitive or offensive application.

Final independent [deploy](verified-deploy.json) and [stop](verified-stop.json) audits passed: 4,096,000 additional full-budget outputs and 2,087,043 actually sampled stop-first outputs, every output and terminal reward independently verified; no post-stop proposal counted, all padding untouched. In total across the twelve full-budget arms and three stop arms **26,663,043 actual training proposals** independently checked. Exact selected n6 conditional distributions, all heldout labels, score gradients and source/stream identities also reconciled. Parent's full allowed-mass check is separately preserved in [importance_access](../importance_access/). Generated local sampler shared object is untracked build output and is not needed for reproduction; compile sources with the recorded sbatch commands.
