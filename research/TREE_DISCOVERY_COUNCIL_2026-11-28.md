# Council critique: useful proposals are not yet mathematical intuition

User judged the editing/recombination suggestions insufficiently magical;
three independent reviewers challenged the interpretation and proposed
discriminating tests. No training launched.

## What we actually have

Raw-score CEM is elite imitation coupled to local search, not ordinary
RLVR. 768 vs 2 and 833 vs 3 successful search endpoints at matched
verifier calls, but all initial proposals and final unaided samples
fail. The historical frozen-start probe supports a learned-distribution
effect. It does not establish reusable mathematical understanding.
A trivial property such as degree multiplicity/independence number or
alignment with the optimizer may explain the effect.

## First decisive experiments (diagnostics, no intervention)

- Freeze n56/i28 and n56/i27 learned proposers (same n permits direct
  comparison). Evaluate a 2x2 proposer-training-objective vs search-
  objective matrix, with identical search horizon and actual verifier
  calls. Uniform, graph relabeling (same topology), shuffled Prufer
  positions (same per-vertex degrees, altered topology) controls.
  If i28-trained proposals reach i27 while i27-trained cannot, evidence
  for transferable useful experience not obtained by direct training.
  All zero is a legitimate negative outcome.
- Swap local solver (raw greedy, normalized greedy, score-blind legal
  moves, another native search) at matched calls. Analyze degree,
  independence number, initial raw and normalized scores and shape;
  degree-matching is a specific control, not proof all confounders
  eliminated. If benefit survives, stronger evidence for transferable
  structural information rather than optimizer co-adaptation. If gain
  survives shuffling, degree distribution may suffice to explain it.
  No motif constraints/rewards.
- Count exact unlabeled successes, endpoint and candidate hits separately,
  success vs actual calls. Negative outcome can justify dropping branch.

## Two more open-ended ideas (not yet selected)

1. Terminal-reward dilation: policy proposes a complete object. Fixed
   target-blind random legal perturbation K_h then terminal native
   verification; no score-guided choice or supplied witness. This exposes
   reward basin, and annealing h to zero tests unassisted transfer.
   Changes expected training objective, although terminal predicate
   unchanged. First measure if random perturbation hits at all; compare
   ordinary at matched calls and perturbation-only evaluation. Not a
   novelty claim, nor immediate recommendation.
2. Discover a mathematical construction algorithm, not an object.
   Policy emits executable generic bounded tree-generation or tree-edit
   program (loops, branches, generic primitives); evaluate same program
   on multiple independently sampled n/index/count or starting trees,
   with independently certified targets and disjoint unseen instances.
   Exact final property only, no motif or aesthetic labels, charge
   operations. New task specification, not an exploration-only
   intervention. Finite tests do not prove general infinite family.
   Analytic multi-violation constructions are evaluation witnesses,
   not templates. Closely related program-discovery methods exist;
   research opportunity is observing what a small learner independently
   learns, not claiming new algorithm.

Council convergence: audit the learned structure and cross-objective
transfer before selecting a mechanism; program-level mathematical
discovery is most interesting ambitious branch. No need to force
editing or recombination.
