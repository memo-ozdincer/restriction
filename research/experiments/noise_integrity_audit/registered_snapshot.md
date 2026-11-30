# Integrity audit: are the noise gains real computation?

Question: are apparent perfect frozen results caused by nonrandom noise,
label leakage, a scoring error, or a shortcut? No method changes. Replay
one original 16-channel NAND pair and one 2-channel NAND pair from their
exact registered training configurations on CPU, instrumenting the actual
forward-call noise tensors at selected training updates. Compare archived
fork hashes, weights, rewards and evaluations; inspect randomness across
ticks, rollouts, nodes and channels, label correlations, repeated groups,
and evaluation-time absence of noise. Independent computation traces
use frozen saved weights, hand-defined gates and independently built
random DAGs, exhaustive small input enumeration, counterfactual bit
flips and graph renumbering. Decode every internal node using the ordinary
final readout; record actual trajectory and first persistent correct
time, not just terminal performance. Compare ordinary and noise-trained
models on the same graph and task. Explicitly test counterexamples and
the already observed failure case, not only successes.
