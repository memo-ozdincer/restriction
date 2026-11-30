# Stateless graph processor follow-up
Discriminating architecture control registered before any primary outcomes:
the synchronous recurrent self-state may be the entire bottleneck. Remove
self-history entirely and instead spend a comparable matrix budget on a
second feedforward tanh layer: h'=tanh(tanh(sum_children@L + x@O + b)@S + b2).
Updates propagate from leaves only. At clean inference, every node reaches
its exact deterministic feedforward result once information traverses the
graph, eliminating temporal self-state drift by construction. This does not
ensure correct composition across depths (the set of encountered inputs may
still change). Compare ordinary vs noise in this architecture to determine
whether noise can help even where recurrent settling is structurally absent.
Six paired seeds, both exact prior task schedules, four objectives, all
evaluation banks. Architecture has approximately matched parameters to
tanh width16 and two matrix multiplications per node-tick. No oracle
intermediate labels or supplied symbolic semantics. No checkpoint selection.
