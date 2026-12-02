# Discriminating follow-up: noise during native acquisition

The first pilot established that all three static-memory CE seeds learn
each 1–4-hop task (>=90% qualification), placing capacity outside the
simplest explanation for ordinary RL failure. All three static ordinary
RL seeds failed. Static noisy CE/RL suffixes therefore test stability
from a supervised base, not acquisition from random initialization.

Question, registered before follow-up launch: Does internal perturbation
make the same architecture discover an iterated pointer routing procedure
under terminal-only RL from random weights? Does timing of exposure
matter?

Exact same static model width32, initial seeds42–44, 800 one-hop +
1200 mixed 1–4-hop steps, same 24 groups x8 proposals per update,
same optimizer/data/action/noise random streams and no extra budget
relative to ordinary RL prefix. Two new arms: noise std .25 throughout
and noise std .25 only starting at mixed-hop training (after 800 steps).
No intermediate labels or other objective changes. No further suffix
training. Compare with frozen archived ordinary RL and CE prefixes
from the primary job, which remain unmodified. Decision: if neither arm
qualifies, don't claim pure RL acquisition transfer; if delayed noise
helps only post-one-hop, it supports acquiring the primitive before
robust composition training; if both qualify, much stronger evidence
of an effect on RL's ability to discover computation. Small 3-seed
diagnostic, not population inference.
