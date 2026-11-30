# Efficiency specialization without losing the learned computation

## Provenance and execution

Trillium shared job 2981079, source 5c6529e. All three high-noise full-adder
final policies reconstructed bit-for-bit (historical max difference 0.0)
with original Adam moments, clock, and task/action RNG. Local Mac
reconstruction differed; remote fallback was NOT used. Every learning arm
continued the same terminal whole-word reward from the same exact
historical checkpoint, no hidden noise during new training, no long-width
inputs. Source and result hashes are archived under
../fragility_panel/results/noise_efficiency_preservation.

One selected competent historical base seed, three continuation streams.
Frozen control uses no new training. Seven learning arms get identical
proposal counts and padded recurrent work; active reward depth differs
intentionally.

## Primary Pareto outcomes

Exact whole-word success probability (%). Native test bank of 128 width5
words at 4 ticks, long shared independent 64-word width256 bank at512.
Three paired continuation streams. Native exhaustive covers all 2,048
width5 input words.

| Method | Width5 native4 bank | Native4 exhaustive | Width256 random | Greedy at256 |
|---|---:|---:|---:|---:|
| Frozen | 85.58 | 85.86 | 99.03 | 192/192 |
| Ordinary retained Adam | 91.31 | 90.53 | 32.29 | 64/192 |
| Skip exact zero gradient updates | 89.70 | 90.21 | 64.96 | 128/192 |
| Current gradient only / retained second moment | 89.45 | 89.98 | 32.72 | 64/192 |
| Anchor to initial weight radius | 85.72 | 86.87 | 98.91 | 192/192 |
| Free updates, cumulative path matched to anchor | 89.48 | 90.01 | ~0 | 0/192 |
| Mixed 4+6 ticks | 90.14 | 89.60 | ~0 | 0/192 |
| Mixed 4+32 ticks | **91.01** | **90.21** | **96.48** | **189/192** |

Mixed 4+32 per stream:
- Native4 bank 89.71%, 91.27%, 92.04%; frozen 84.90%, 86.79%, 85.06%.
- Exhaustive native4 90.48%, 89.70%, 90.45%; frozen 86.88%, 86.60%, 84.09%.
- Uniform width256/512 93.30%, 98.28%, 97.85%; frozen 98.93%, 99.06%, 99.11%.

For the causal left-neighbor recurrence, four ticks can access only the
current and previous three input nodes at an output cell. Exhaustive
locality calculation gives per-bit Bayes caps [1,1,1,.9375,.9375,.96875]
on width5, so full-word expected success cannot exceed 93.75%. A
constructive local rule assuming carry0 outside the available window gives
90.625% over exact uniform support. Neither diagnostic is used to train.
A finite random bank can exceed the population bound. The mixed method
learns genuine faster solving rather than freeze-only retention, near
that constructive local witness.

## Caveats: stress distributions and compute

Mean exact width256 whole-word scores:

| Method | Uniform512 | Balanced512 | Propagate512 | Balanced1024 | Propagate1024 |
|---|---:|---:|---:|---:|---:|
| Frozen | 99.03 | 94.23 | 77.45 | 96.83 | 94.09 |
| Ordinary | 32.29 | 36.96 | 84.34 | 37.49 | 96.32 |
| Anchor | 98.91 | 95.74 | 80.59 | 98.33 | 98.79 |
| Mix4+32 | 96.48 | 72.65 | 59.86 | 78.34 | 66.63 |

Uniform whole-word retention is substantial, but mixed-depth training
is NOT full preservation on hard carry chains. The old native6 mean is
98.01% mix4+32 versus frozen98.63%. Mix4+6 six-tick training reward
success remains 99.7–99.8% despite every stream losing 256-bit uniform
accuracy. Training depth matters beyond preserving historical native score.

Across three streams, each learning arm has 921,600 terminal proposals
and 118,321,152 padded recurrent forward node-ticks (same backward).
Actual executed recurrent passes include dummy zero-credit later ticks
in ordinary. Active credit-depth ticks, however, are 14,790,144 fixed,
18,487,680 mix6, 66,555,648 mix32 (4.5× fixed). Mixed methods have half
as many four-tick proposals as fixed. This matches actual padded compute
and reward proposals, not equally efficient useful active computation.
Active-compute matched extra short proposals would be a separate test.

## Interpretation

- Exact zero-gradient skip protects two of three 256-bit policies but
  suppressing Adam first momentum protects only one. Not a universal
  method; prior studies show zero-gradient movement can also acquire.
- Ordinary moves all 2,400 times, including 1,565 zero-gradient steps;
  skip actually moves 868; mix32 moves all 2,400 including 1,642
  zero-gradient steps, yet largely preserves the useful procedure.
- Anchor reaches 1%-radius (L2 .1221–.1233) despite cumulative path
  ~6.85–7.12. Step-matched unanchored control has matched cumulative
  paths (absolute matching error below1.33e-5 per stream), displacements
  ~1.88–2.17, and loses all three long policies. Local trust can stabilize
  the algorithm, but offers much less native gain.
- Mix32 endpoint L2 ~1.23–1.40, not simply freezing. Stream0 temporarily
  drops width32/64 accuracy ~.998→.569 by step100, recovers .989 at200
  and .997 at800, without any longer input training. Generic terminal
  training at a deeper computation horizon can re-enter a generalizing
  regime; causally how this occurs remains unresolved.
- No human selected arithmetic procedure, auxiliary labels or longer
  inputs used, but a designed computation-depth distribution is an
  intervention. No claim of unlimited algorithmic correctness.

## Verification

replay.py independently reloads every final policy and recomputes all
48 primary native/256 panels. All sampled and greedy counts match
exactly. Three expected probabilities exceed its originally specified
1e-6 Mac-vs-AMD tolerance (max2.29391655e-6; anchor0,current1,fixed2
at256); the script writes replay.json and its assertion fails. This
negligible numerical discrepancy does not change counts or rounded
results. No silent tolerance relaxation. native_exhaustive.py verifies
all native greedy outputs and exact finite-domain probabilities.
locality_bound.py computes causal bounds on that same support and is
not connected to training. No further reward-bearing training conducted.
