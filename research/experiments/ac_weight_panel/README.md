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

Further novelty review: [3PO/variational parameter exploration](https://arxiv.org/abs/2608.09805),
[PSN-GRPO](https://arxiv.org/abs/2602.02555), [ASE online activation
steering](https://arxiv.org/abs/2610.27012), [latent rollout perturbation](https://arxiv.org/abs/2608.21595),
[off-principal RLVR weight updates](https://arxiv.org/abs/2511.08567),
[RLVR activation geometry and gradient projection](https://arxiv.org/abs/2609.34344),
[rank-one trajectory extrapolation](https://arxiv.org/abs/2605.21468),
[RLVR training linearity](https://arxiv.org/abs/2601.04537), and
[RL-native optimization/merging](https://arxiv.org/abs/2607.19331).
[Behavior Knowledge Merge in Reinforced Agentic Models](https://arxiv.org/abs/2601.13572)
and [Task Arithmetic](https://arxiv.org/abs/2212.04089) overlap broad
weight-delta transfer. These are important precedents: neither noise,
activation steering, rollback/interpolation nor general weight merging
alone should be presented as new. Exact action-level diagnostics can
still reveal a distinct failure mechanism and motivate a falsifiable
new weight-training procedure.

## Completed results and adjudication

### Representation and local complementary computation

[Matched causal representation study](../ac_weight_repr/README.md).
Seed45 ordinary 1.41% root success, branch 91.70%; transplanting branch
hidden trunk into ordinary output head gives 83.57%, head-only 5.20%.
Four matched units selected by large normalized weight delta give 44.66%,
eight 69.09%, sixteen 85.31%; small/random controls much weaker in this
historical example. This localizes causal change but not semantic neurons.

More important seed44 root340520: two independently weak same-fork
policies ordinary 3.11%, branch 4.13%; arithmetic midpoint 73.41%,
statewise probability mean 48.46%, logit mean 76.59%, episode mixture
3.62%. Exact trajectory evidence: branch strongly selects opening
action10 (97.32% vs ordinary1.90%); ordinary strongly selects following
three actions (97.63%,99.81%,93.24% vs branch34.32%,6.24%,2.80%).
Both largely know the suffix. The midpoint combines mutually incomplete
local behaviors; logit mean performs even better, so no uniquely
weight-specific synergy. Same policy/state activations are identical;
conditional successful first-action samples alone cannot identify hidden
representation difference.

Broad frozen audit: on 124 held-out-canonical-group nonrepresentative
variants per seed, ordinary14.985%, branch19.137%, weight midpoint14.567%,
donor trunk13.942%, head12.401%, probability mean16.142%, logit
mean15.076%. Original four representatives gave midpoint9.77% vs
ordinary3.20%. Thus local complementarity is real; broad superiority
is not demonstrated. Train-only selection did not choose midpoint,
which sacrifices some training performance.

### Protected noise fails to consolidate

[Protected perturbation experiment](../ac_weight_mechanisms/README.md),
Trillium2978433, 16 training runs. Geometry preserves probabilities
on verified successful training-state anchors while perturbing other
states, but exact held-out probability after noise then ordinary
continuation: ordinary6.26%, equal-norm isotropic6.15%, projected-null
1.15%, protected-KL-matched isotropic0.36%. No evidence that simply
preserving already successful behavior produces a superior RL algorithm.

### Rollback and activation gain

[Weight generalization](../ac_weight_generalization/README.md).
Coherent parameter noise does not consistently beat per-step resampling.
Historical 25% checkpoint rollback improves original representative
barriers3.20%→7.62%, beats KL-matched random/temperature and forward
extrapolation, but on 124 additional held-out-group variants essentially
unchanged (14.985%→14.982%). Matched periodic rollback in new local
ordinary training: held-out nonrep17.542% ordinary vs15.693% rollback.
New common fork differs historical cross-platform trajectory; arms
are exactly matched within local run. Generic activation gain also
inferior to controls. Independent dense recurrence and replay archived.

### Donor-free ordinary training and fixed merging

[Merge preregistration](../ac_weight_repr/MERGE_PLAN.md), Trillium2978453.
Eight paired blocks, five arms, ordinary terminal reward only, same
common snapshot, task schedule and total padded primitive proposals.
Exact held-out-group nonrepresentative mean success: full ordinary13.80%,
full periodic optimizer reset11.12%, half-batch serial reset13.99%,
independent endpoint midpoint11.11%, periodic synchronized midpoint
12.07%, isolated train-selected13.47%. The proposed unconditional
weight averaging is not a generalizable improvement. Weight-space
complementarity does not imply ordinary weight merging consistently
finds useful complementarity.

## Scientific conclusion and next hypothesis

No generalizable weight-level training improvement established in this
panel. Stronger result is causal demonstration of complementary partial
competencies: two policies each fail end-to-end, one knows opening,
the other knows continuation, and a blend can execute both. This is
not just a policy having a latent suffix; complementary components
may be distributed across different optimization trajectories.
The bottleneck is finding and composing useful components reliably
without privileged gateway labels, not just perturbing weights.
A future experiment could measure whether training-only verifier
evidence identifies complementary behavior *in composition*, rather
than individually high training-score checkpoints. It would need
a new independent task-family benchmark; existing single-family
historical roots are inadequate for a new general method claim.
Do not claim novelty over ASE/3PO/PSN, WARP, policy merging or ISO.
