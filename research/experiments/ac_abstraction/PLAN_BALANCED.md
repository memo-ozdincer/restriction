# Registered follow-up (after 2963438; before new training)

First pilot yielded a specific possible failure mechanism: macro policy gates
collapsed. Endogenous selected macros in only 4,690–8,168 instances per
seed across ~1.82–1.87M active post-fork primitive slots; even the upper
bound on the proportion of all decision points is 0.26–0.45%. The final
macro-selector probability on heldout depth4–9 averaged 0.026–0.179%
across seeds, despite 12 of 24 nominal choices being macro options.
The conditional program-effect audit nevertheless found mean exact
distance reduction +0.115 for endogenous vs +0.015 random equal-length
primitives; learned stepwise state-feedback policy +0.620. The main
failure may thus be starvation of macro selector and author token gradients,
or the absence of any benefit of precommitment in this setting.

Follow-up: unchanged terminal reward, graph, roots, primitive horizon,
architecture, program grammar, common prefix, batch and number of updates.
During optional half of training episodes, at each legal decision boundary,
randomly allocate 25% to macro choice and 75% to primitive choice; if no
macro fits remaining horizon choose primitive. Primitive-only half unchanged.
Mask the other group and use the exact conditional log-probability score
for policy-gradient, so external action-group allocation receives no
learned gradient. Identical allocation probability for random/frequency/
endogenous. This is externally allocated exploration, not fully autonomous
selection. Relative group logits are not trained as a group probability;
library-on free-choice evaluation is descriptive only. Primary outcome
remains primitive-only heldout solve rate with original evaluator. Also
report library-on under fixed allocation (direct trained-policy use).
Reuse the exact ordinary baseline if fork hashes coincide; 3×4 pairs,
no increase in training budget. Record actual decision, allocated group,
planned and executed token counts. This test distinguishes insufficient
opportunity from lack of utility relative to random/frequency programs.
No follow-up just for more seeds.
