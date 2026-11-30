# Supervised controls for prior negative domains

Hypothesis: terminal-label supervision can rescue native learning or scale
transfer where terminal-only RL (with or without noise) did not.
Reproduce exact binary sort and graph reach/nearest/distance3 tasks using
their prior implementation snapshots, same seeds/batches/rollout replicas/
optimizer/update counts and calibrated forward passes in sort. Change
only policy-gradient objective to terminal-label cross entropy (sum of
all output bits in sort), with clean or hidden .3 noise continuation.
The supervised objective receives final labels, not intermediate algorithm
state. Existing RL results are the controls. Not a reproduction of published
supervised architectures; this isolates supervision in our architecture.
