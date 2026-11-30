# Architecture transfer: registered controlled comparison
Hypothesis: hidden-state noise can improve held-out composition in gated
recurrent processors as well as simple tanh graphs, even when terminal-only
supervision is unchanged; hard discrete states might remove the advantage.
A negative result in gated/discrete architectures limits the original claim.

Use 6 new paired seeds (221–226), two tasks (NAND and mixed MIN/RPS) and
four graph processor cells: exact existing tied tanh width16; sign-quantized
tanh width16 (same weights, straight-through gradient through hard sign);
GRU width9; LSTM width7. Widths approximately match trainable parameters,
not exact FLOPs. All see identical task graph topology, terminal rewards
or terminal CE labels, task/action/noise RNG streams within architecture,
updates, prompt/replica count, Adam clipping, shared parameters across ticks,
and zero initial hidden state. Noise .3 Gaussian added to outgoing hidden
state each tick after update; for LSTM private cell memory is untouched.
No oracle intermediate values. Quantized eval states are hard ±1, during
training additive noise follows quantization (STE derivative is explicit
biased surrogate). Ordinary/not-noisy comparisons remain paired within
each architecture. This is not a reproduction of discrete-neural-reasoning
papers (which use specialized supervision/architectures). These are
standard cell equations embedded in the same supplied graph.

NAND uses verbatim prior capacity generator/training protocol: 3000 updates,
ordinary prefix1800, 24x8 replicas, six ticks, same depth curriculum, new seeds.
Mixed uses prior mixed experiment generator: homogeneous MIN/RPS first
3000 updates, 50% shallow mixed after that through update4200, common
ordinary prefix1800; banks exactly prior mixed banks. Intermediate
checkpoint evaluated before mixed exposure (3000) to distinguish
zero-shot mixing, no selection. No checkpoint filtering, every endpoint.
Use direct matrix-operation FLOP estimates (not identical FLOPs across
architectures), exact node-tick and rollout counts, parameter counts;
noise versus ordinary matched within cell. Each paired arm uses same
weight initialization and optimizer moment fork. Same frozen terminal
readouts for native and OOD, registered 2(D+1) ticks and extended 4(D+1)
for NAND. Mixed uses existing registered horizon. Report native
qualification and full unconditioned results plus jointly qualified
paired endpoints. Mixed DAG banks include prior random DAG and flip
counterfactuals; supplied computation graph is not algorithm discovery.
