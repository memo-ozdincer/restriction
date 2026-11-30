# Discovery, transport and preservation of learned computation

Follow-up to the snapshot-reuse causal and optimizer findings, retaining the original three research threads: direct full-distribution training, alternative exploration, and conversion/preservation of acquired capabilities. All experiments concern small recurrent policies in abstract graph and arithmetic tasks; no general claim about LLMs follows yet.

## Main findings

- Direct long-distribution corridor training can acquire an effective long computation too, and can lose it under tiny optimizer movement. Its failure can be at the first decision rather than loss of selectivity at the second. Direct long arithmetic from the competent short checkpoint remains much weaker than hidden-noise training even at ten times the budget (separate concurrent investigation).
- High hidden noise is not equivalent to higher policy entropy or preferential credit for rare successful outputs. At comparable native performance, noise yields much more arithmetic length generalization than those particular controls. Logit noise can also generate meaningful extrapolation; temperature occasionally does.
- Global weight sensitivity is not the explanation by itself. Five historical zero-gradient Adam updates destroy long corridor competence at 0.453% relative L2 displacement; 16 random equally sized perturbations retain it. The full-adder computation is robust to 1% random perturbations and aligned same-base averaging.
- Transport is possible: whole noise-trained arithmetic backbones work with ordinary readouts (~99.2% exact long words), but the reverse transplant does not. Partial matrix swaps may fail. This complements the original single-node goal-signal transplant (a different experiment at the activation level).
- Ordinary four-tick specialization raises native arithmetic success but erases much of the long computation. Readout-only specialization of the hybrid improves short performance and retains long competence; the random equal-sized parameter mask fails. This indicates a functional separation rather than merely smaller trainable parameter count.
- Mixed-depth training (four and 32 recurrent ticks, same short tasks, same terminal reward, full parameters) improves short execution from 85.58% to 91.01%, preserving 96.48% long256 success versus frozen 99.03% and ordinary 32.29%. Four/six mixture does not suffice. The mixed32 arm has 4.5x active recurrent work despite equal padded compute/proposals, and stress-case preservation is incomplete. It is a promising generic intervention, not a general solution.

## Evidence

- [First wave and compute accounting](experiments/fragility_panel/README.md)
- [Weight geometry and transport](experiments/fragility_weight_geometry/README.md)
- [Exploration alternatives](experiments/fragility_exploration_compare/RESULTS.md)
- [Readout specialization](experiments/fragility_readout_transfer/RESULTS.md)
- [Mixed-depth specialization](experiments/noise_efficiency_preservation/RESULTS.md)
- [Direct long arithmetic (concurrent work)](experiments/noise_direct_long/RESULTS.md)
- [Checkpoint selection and direct selectivity audit](experiments/fragility_checkpoint_selector/README.md)
- [Dense optimizer acquisition experiment](experiments/fragility_acquisition_optimizer/README.md)

The central distinction is discovery, retention, and detection: the same optimizer can generate or destroy a computation; retaining a capability is not equivalent to locating it from ordinary reward; and preservation should not require human labels for the discovered algorithm. The activation transplant demonstrates causal use of a signal, not that all successful learned policies implement it.
