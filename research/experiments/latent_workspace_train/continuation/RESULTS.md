# Removing the source from a competent model

After ordinary training the model solved 69/70 changed native pairs with the source. From those same competent weights we compared 192 further training opportunities with full access, immediate masking, or a progressive source-attention penalty followed by 64 hard-sealed steps. An additional arm continued the initial sealed policy under the seal. All four started from fresh optimizer moments, had the same update-opportunity and proposal budgets, and received the same 1,536 fresh training prompts in exactly the same order. We used the same held-out panel as a post-discovery follow-up. Every endpoint also passed an exact whole-vocabulary blind logit test using both versions in the same tensor.

| Starting policy → continuation | Native changed pairs with source /70 | Native changed pairs sealed /70 | New +2 changed pairs sealed /35 | Native individual answers under seal /312 |
|---|---:|---:|---:|---:|
| Ordinary → ordinary | 69 | 0 | 0 | 29 |
| Ordinary → abrupt seal | 11 | 2 | 0 | 98 |
| Ordinary → gradual seal | 27 | 0 | 0 | 64 |
| Sealed → more sealed | 3 | 2 | 0 | 144 |

The gradually masked model preserved more of the source-visible skill than the abrupt switch, but neither converted it into reliable sealed execution. The longer sealed learner scored 144/312 individual answers against 44/312 when fully blinded. This deserves a more specific description than complete collapse. On questions whose final assignment wrote a literal it got 72/92 versus 14/92 blind, while its ability to track the edited initial value stayed low. [Targeted literal-edit test](../literals/PLAN.md)

These comparisons cover one training seed, one six-slot interface and one predetermined mask schedule. Finite bias during the ramp allowed the model to keep reading source positions; inference results in the table use either the exact hard seal or normal full access. No human labels on the workspace. Job 1478099, def-zhijing, one H100, 3m37s, exit zero. [Registered rationale](PLAN.md) · [All scores](summary.json) · [Checkpoints and scripts](accounting.txt).
