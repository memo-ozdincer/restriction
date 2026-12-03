# Objective-preserving access may have no useful gradient even when success becomes likely

## Exact identity
For a fixed root, original policy Pθ(a), deterministic terminal reward R(a)∈{0,1}, history H of verified rejected complete outcomes (R=0), allowed event A=Hᶜ with mass Z=Pθ(A)>0, conditional sampler Q=Pθ/Z on A. Let g(a)=R(a)∇θ log Pθ(a), and use stop-gradient importance-weighted G=Zg(a), a∼Q.

E_Q[G|H] = ∑_{a∈A} Pθ(a)R(a)∇log Pθ(a) = ∑_a ∇Pθ(a)R(a) = ∇E_P R.

Because the equality holds conditional on **any** history consisting only of known failures, histories can be adaptively collected without differentiating their probability. This is a gradient estimator of the original, unconditioned per-root expected terminal reward, not cumulative success of the search history. It requires exact original probabilities, exact conditional mass, exact deterministic verifier, and a fixed current policy during the history. If all allowed mass zero, all probability-supported actions are known failures and original gradient is zero under ordinary differentiability conditions; no conditional sample defined.

Similarly E_Q[GGᵀ|H]=Z E_P[ggᵀ], because excluded g=0. The covariance reduction is (1−Z) E_P[ggᵀ] positive semidefinite. For a single successful complete answer of original probability p and nonzero fixed score vector, scalar variance ratio is (Z−p)/(1−p), between0 and1, subject to p<1. This is conventional conditional importance Monte Carlo, no novelty claim. It **cannot increase the true objective gradient**; it can reduce estimator variance. In particular, raising conditional success probability to1 by excluding wrong mass does not make the expected gradient large if original p is astronomically small.

## Independent exhaustive audit on actual starved model

Use archived sibling frozen gate from source independent43. Enumerate all256 (n4) or46,656 (n6) complete outputs per root. For each observed failure-only history, independently sum only positive allowed probabilities, not subtract excluded mass. Verify every action legal, every binary terminal label exact, and all65,536 stored conditional log masses (4 panels ×128 roots×128 draws) to worst1.422e−14 absolute log error. No source sampler imported, no new sampling/training.

| Nonidentity p2 panel | Ordinary actual successes | Failure-only successes | Median original exact p | Median conditional mass Z | Median original logit gradient norm |
|---|---:|---:|---:|---:|---:|
| n4 (95 roots) |0|819|1.20e−47|1.71e−26|3.38e−47|
| n6 (122 roots) |0|25|3.83e−69|1.21e−16|1.24e−68|

The median conditional variance ratio at n6 is ~1.21e−16, but absolute objective gradient is tiny. Many original gradients would underflow if represented directly in float32. For the actual n6 root48, IDs [186,25,775,1001,362,21], f=[3,1,2,4,0,5], exact target f²=[4,1,2,0,3,5], original p=3.4016e−22, at history draw124 conditional p=.61858 and actual success; Z=5.4991e−22. Even after access, original exact gradient norm=8.3322e−22. n4 root84 similarly conditional p=.99942 despite original p=2.44e−16; actual success.

The observed IS estimate of mean nonidentity n6 original p is1.269e−24 vs exact2.789e−24 (single finite bank; not claim equality in sampled realization), while ordinary sampled estimator is zero. Crucially the objective-preserving estimate is not25 successes treated as ordinary positive-gradient-sized events. The conditional objective and group-normalized advantages have different weighting; their success is not evidence of unbiased optimizing the original expectation.

For p1 learned easy operation, median Z≈1 and already near-certain reward, so exclusion leaves most native behavior unchanged. The independent raw arrays include root-level P, per-draw Z, conditional probability and exact logit gradient norms. This is a strong discriminator: **access to actual correct outputs can be increased without increasing the true expected objective gradient**. Any efficient learning consequence of conditional GRPO may rely on different weighting of these rare verified successes, not variance reduction alone. See sibling registered training followup for actual optimizer outcome.

## Success-conditioned gradient consequence (registered before further training)

Because the excluded set consists exclusively of actual failures, for every fixed history H and every successful action a:
Qθ(a | R=1,H) = Pθ(a | R=1).
History-dependent exclusion changes how often success occurs, not the distribution *among* successful outputs at a fixed policy. A first successful draw from any adaptive failure-only history, conditioned on finding a success before a fixed cap, consequently follows the original success-conditional distribution (mixture of identical conditional distributions across possible history/draw index). Thus E[∇log Pθ(a) | first successful draw] = ∇log Pθ(R=1), when original success mass is positive and current policy fixed during the history. This is a log-success objective for the individual root, not its mean terminal reward. It keeps the true verifier, but changes objective/root weighting. Roots not solved within cap provide no such gradient; globally pooling successes weights roots by attained success frequencies, while one per found root equalizes those roots only. This is success-weighted maximum-likelihood/MML adjacent, not novelty. All-outcome exclusion can alter the conditional success distribution because it may remove already reached valid solutions.

This identity motivates a concrete efficiency test: stop each root on first verified success (no guess about difficulty), use one self-generated successful outcome as the gradient sample, and charge actual verifier calls. Easy mastered roots cease wasting repeated correct outputs; difficult roots retain the full bounded exposure opportunity. Compare ordinary sampling at T1/T4 with exactly the same stop rule and unique roots/updates. Never call it same mean-RL objective or a free improvement if training root coverage differs. 

## Deterministic rank boundary

Independent exact likelihood rank on full n^n map universe: n4 nonidentity median target rank139, max256; deterministic top64 covers19/95 vs failure-only first64 actual18. n6 median target rank13,653, max42,042; top64 covers1/122, stochastic failure-only first64 covers2 (ranks45 and67); top128 covers2, same as both64 stochastic histories combined. Thus rare absolute probability does not always imply high rank; deterministic enumeration captures most observed success access, while one rank67 target is reached at stochastic draw60. This motivated the separate actual topk_first training comparator, which matched n6 acquisition with fewer verifier calls. No stochastic uniqueness claim.
