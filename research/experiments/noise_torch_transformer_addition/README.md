# Relative-position recurrent Transformer on addition without a supplied circuit

Hypothesis: if hidden-noise gains reflect a limitation specific to the tiny
tanh executor, a stronger relative-position-aware attention processor may
already learn the arithmetic from terminal feedback. Conversely, noise
could improve learned carry composition in a standard attention architecture.

Two recurrent Transformer processors using PyTorch's scaled-dot-product
attention and LayerNorm/MLP: full attention with trainable clipped signed
relative-position bias, and local attention (window ±1) with the same
bias. Both see paired operand bits, carry-in marker, start/end markers,
no supplied arithmetic circuit, no intermediate carry labels. Hidden
width32, four heads, MLP64, shared block across all six training ticks,
no dropout. Paired four seeds (42–45), four objectives (terminal exact
whole-word RL / output-bit CE, ordinary/noise .3 after recurrent block),
3000 updates, common ordinary prefix1800, batch24 ×8 rollouts, Adam .003,
gradient clip1. Relative biases are a stronger length-compatible
architectural prior, not a reproduction of a cited position-coupling
paper. Both architectures receive the same tasks/rollouts. Dense attention
masked or global has different effective dependencies; count actual
dense token-pair work and parameters, not claims of matched FLOPs across
other architectures.

Training widths2–5 inclusive, uniform operands and carry-in, output
width+1 including overflow. Evaluation native width5 at six ticks and
fresh random widths8,16,32,64,128 (2(w+1) ticks), forced all-propagate
and internal generate→propagate cases. Equal noise-free inference per arm.
Report exact greedy whole-word and product probabilities, per-bit
accuracy, native failure rates, all seeds. No solution labels in RL.
This is an addition algorithm task, not supplied circuit execution.
