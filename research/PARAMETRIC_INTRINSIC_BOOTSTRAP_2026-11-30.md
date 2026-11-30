# Intrinsic bootstrapping of elegant mathematical constructions

## User idea-dump (verbatim)

> Okay. So all we need to do is find a way to teach the model the way of those more difficult proofs, through exposure or something else, without explicit heuristics that may overfit to just the ones WE know... the coprime to 6 one is interesting how it found it cuz we didn't say anything, but it was random search so who knows.
>
> Council can brainstorm how we can try and teach those elegant solutions, we can focus on that. I'm guessing the literature would be like a "SFT-type" example driven bootstrapping, or actually idk.

## Motivation

[Parametric pilots](PARAMETRIC_MATHEMATICAL_CONSTRUCTION_2026-11-28.md):
random search sometimes finds a generalizing construction, but learning
fails on harder representable tasks. Known nine-node graph and 31-node
tree programs fit the language; no witnesses supplied during search.
The goal is not to teach those known programs, but to acquire broader
capabilities which make such discoveries accessible.

## Council proposals

1. **Self-generated semantic pretraining / inverse synthesis.**
   Generate arbitrary bounded random programs, execute on input panels,
   turn their observed behavior into synthesis tasks. Train an inverse
   generator to match behavior with any program (binary verifier), or
   self-generated program/output SFT as a separate comparison. No
   target constructions or expert demonstrations. Controls syntax-only
   SFT on same tokens, shuffled behavior association, ordinary target
   RL at matched budget. Test unseen behavior and longer programs.
   Then switch to unchanged target objective and test first-hit/final
   unassisted construction. Input-output synthesis differs from
   property-constrained target; relation-language variant mechanically
   generates random equality/inequality and finite quantification
   queries over behavior, retains observed truth values, conditions
   synthesis on those queries. No handpicked mathematical predicates
   analogous to particular Latin or graph motifs. Task interface and
   expected objective change during pretraining; disclose this.
2. **Blind equivalence and compression practice.** Random executable
   expression or its behavior defines a native exact target. Ask for
   any equivalent program under a fixed smaller resource cap. No
   human-preferred transformation or elegance reward. Train on
   independently generated tasks, evaluate heldout exact finite input
   panels, transfer to original construction. This may teach
   mathematical composition/cancellation, or merely syntax-specific
   rewriting; composition/generalization are empirical.
3. **Uniform verifier-obligation sampling.** Where the target verifier
   decomposes into a native conjunction (e.g. Latin constraints),
   mechanically choose random subsets, require every selected one
   at terminal, then restore full verifier. No hand-selected easy
   conditions. Compare ordinary binary, fixed subset, subset->full,
   dense fraction-passed baseline. Charge atomic checks and final
   verifier. It changes training objective; plausible gradient
   creation, does not establish elegance or preserve all invariants.
4. **Endogenous library discovery.** Reuse program fragments discovered
   in generated tasks via a generic library-learning mechanism.
   No analyst-selected motifs, witness templates, or preferred
   algorithms. Evaluate whether acquired programs still execute
   in primitive language. Heuristic fragment selection can overfit;
   compare syntax-only / random-library baselines.

Three agents independently converged on semantic pretraining as
the strongest direction. A small conditional model (e.g. transformer)
is needed to connect input/relations with program generation; a
fixed independent categorical policy may not represent that mapping.
First establish genuine semantic competence, then test target transfer.
If no target success, avoid blindly scaling repetitions.

## Prior-art anchors (council primary-source review)

- [DreamCoder](https://arxiv.org/abs/2006.08381): dreamed executable
  tasks and learned reusable libraries.
- [CodeIt](https://proceedings.mlr.press/v235/butt24a.html): hindsight
  relabels attempted program outputs and trains imitation.
- [Absolute Zero](https://arxiv.org/abs/2505.03335): executor-verified
  self-generated induction, deduction, abduction tasks.

Self-generated SFT/RL and semantic curricula are not new per se.
The research question is whether semantic learning from the environment
can unlock previously inaccessible *property-constrained parametric*
mathematical constructions with no supplied mathematical templates.
No experiments run by this critique round.
