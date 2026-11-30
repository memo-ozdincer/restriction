# Frozen evaluator scalability and topology

Hypothesis: frozen NAND models trained on <=15-node trees can execute
substantially larger supplied circuits; alternative equivalent circuits
and independent variation of size/depth/output count expose failure limits.
No retraining. Evaluate all four ordinary and four hidden-noise models at
equal 2(D+1) ticks, where D is maximum circuit depth. Additional time points
on selected tasks only. Carry-lookahead vs ripple adders; schoolbook vs
carry-save multiplication; balanced popcount; bitonic sorting of 4-bit keys;
modular addition modulo 2^w-1; multiplexers; randomized NAND DAGs with
independently varied depth, output count, and hot-parent fan-out.
Permutation, double-inversion identity rewrites and disconnected junk
serve as semantic equivalence controls. Exact Python integer/reference
oracles and independently simulated logic; report sampled bank sizes,
whole-word greedy and expected correctness, per-bit accuracy, graph metrics.
Large scale tests use smaller predetermined banks (4–16 inputs per policy)
to bound CPU cost; no statistical population claim. All sizes are intended
stress tests, not a promise of perfect generalization.
