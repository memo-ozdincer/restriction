# Alternative research strand: weight-space discovery

## User steering (verbatim)

> We must investigate the representation differences between the models who choose to take that path, and who don't. Ideally, as many things kept stable as possible, perhaps even a model of the same policy that does the correct action vs. not. Then, either we try to interpret it, or we try to see if there's a GENERALIZABLE way of playing with the weights that would go hand in hand in the RL loop with everything else, as a super incredible generzalizable super duper thing we add.
> My thought is weight level, but you can do anything you like. This is the "alternative" branch of our research. I'm working on the RL rewards branch too, and if you have any unusual ideas, feel free to try them or get agents to try them, but your goal and your subagents' goal is to try kind of generalizable weight-level stuff. AFTER you come up with ideas (or your subagents do) research to make sure you're not trying something that someone else already did.
>
> Spin up your subagents, and propose clever experiments. Some agents may do research as well. You are starting now:

## Starting evidence and experimental questions

[Original AC gateway report](../ac_barriers/README.md): final ordinary
seed45 reaches the necessary cap10 solvable region with 1.4216%
probability, but finishes 99.27% conditional on entry. Failed-state
branch fork reaches 91.7452%, conditional finish 99.95%. Most successful
paths use same gateway. All 400 barrier roots are one cyclic-conjugacy
family; this does not establish cross-family mathematical transfer.

This strand changes weight-space exploration/analysis, not the user's
parallel reward/credit mechanisms. The other session's
[gradient-conflict follow-up](../ac_gateway_mechanism/README.md) tests
PCGrad-like root projection and finds broad deterioration, while some
individual gateway probabilities improve. [Credit branch](../ac_gateway_credit/README.md)
has other positive individual examples and aggregate tradeoffs. Keep
directories separate; never pool results or overwrite one another.

Three proposals registered before experiments:

1. Causal representation comparison using same-seed common checkpoint,
   ordinary, branch. Swap trunk/head, matched norm random controls,
   interpolate signed parameter difference; compare action logits and
   hidden activations at identical states. Same fixed feedforward policy
   at identical state has identical activations regardless of sampled
   action; successful vs failed trajectories can differ in action draws
   and subsequent observations, not hidden computation at initial state.
   Assess actual causal changes in exact H64 hitting probability, not
   merely similarity or separability of activations.
2. Protected parameter exploration: estimate functional sensitivity on
   successful training-root visits only, use low-Fisher perturbations
   versus matched random, high-Fisher, historical checkpoint directions.
   Test whether broad policy-space variations preserve existing
   competence while accessing new behaviors; never use held-out gateway
   labels in proposal or selection. Perturbation success at inference is
   not an RL training improvement; a later online experiment must account
   for changed behavior-policy likelihood and compute.
3. Coherent weight-space exploration: same policy and perturbation
   population; sample weights per episode vs per step, temperature/
   action-noise controls matched for ordinary task competence, compare
   rollback and norm-matched random changes. This tests temporal
   consistency without hand-selected mathematical detours. No test
   labels used to choose perturbations.

All exact recurrence quantities are model-based offline analysis for
this small finite puzzle; do not feed them back into RL as supervision.
Use fixed seeds, native transitions and replay; quantify training-root
retention and held-out results separately. No generalization claim
based on a single seed/root or a best-of-many test-selected direction.
If a result is compelling, validate across independent task families
before calling it a general method. No claim of LLM or open-conjecture
results.

## Initial novelty checks after ideation

- [Parameter Space Noise for Exploration](https://arxiv.org/abs/1706.01905)
  already tests coherent parameter perturbations, policy-space distance
  adaptation, on/off-policy algorithms. [NoisyNet](https://arxiv.org/abs/1706.10295)
  learns parametric noise. Generic weight noise is not novel.
- [Learning to Explore with Parameter-Space Noise: A Deep Dive into
  Parameter-Space Noise for RLVR](https://openreview.net/pdf/6d3bac9e323867a7006de85d2a694d45a8220819.pdf)
  directly overlaps RLVR parametric exploration, adaptive scheduling
  and learned geometry. Read in detail before claiming novelty.
- [Natural Policy Gradient Methods with Parameter-based Exploration](https://proceedings.neurips.cc/paper/2010/hash/44c4c17332cace2124a1a836d9fc4b6f-Abstract.html)
  connects Fisher geometry with parameter exploration.
- [Loss of plasticity in deep continual learning](https://doi.org/10.1038/s41586-024-07711-7)
  presents non-gradient weight replacement for maintaining plasticity.
  This suggests possible alternative mechanisms but is prior art, not
  a recommendation to simply transplant continual backprop.

The strongest contribution may be an exact mechanistic explanation of
which weight changes unlock previously inaccessible learned capability,
then a general algorithm motivated by that observation, not inventing
another generic parameter perturbation method.
