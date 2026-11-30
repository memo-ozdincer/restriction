# Recurrent hidden noise on certified Andrews–Curtis barriers

Registered hypothesis: internal additive Gaussian noise may improve mathematical
search-policy generalization after native competence, as opposed to executing a
supplied operation DAG. The existing cap11 finite AC puzzle is deliberately
difficult for our ordinary MLP (held-out exact success 14.99% at 64 moves);
adaptive revival attained 25.91%. All 400 hard roots require a cap11 excursion
and belong to one cyclic family; no cross-family/general AC conjecture claim.
Use unchanged 12 moves, exact graph, task bank and original root-only schedule:
four hard and four moderate roots/update, 32 samples each, horizon64, 600 ordinary
prefix then 900 continuation. Compare three tied per-decision tanh computational
ticks (hidden width32; reset at every decision, same observation and action
mask) with common Adam state, ordinary vs independent .3 Gaussian after each
hidden tick on active decisions, no evaluation noise. Include .1 as secondary
dose check; all branches draw same noise and action streams, fixed padded
slots and same root schedule, no oracle distances or paths in training.
The model architecture differs from the historical MLP; compare causal effects
only between new recurrent branches, and contextually against historical
ordinary/revival. Sample every saved terminal trajectory independently and
exact finite-horizon stationary policy DP on all 128 held-out barriers, including
124 nonrepresentatives, and held-out representative controls and moderate tasks.
Record escape to cap10 component, exact terminal hitting, crossing length11,
native training competence, padded and active compute. Primary endpoint is
mean exact P(success by64) on 124 held-out nonrepresentative barrier starts.
Prequalification: common prefix must have mean exact P(success by64) >=0.5 on
training moderate roots (report all seeds, never drop nonqualifying ones).
No process reward, trajectories or numerical solver features. No selection on
held-out results; every endpoint reported. Four paired seeds42–45.
