# Simpler spatial/temporal stability interventions

Hypothesis: Gaussian noise is not necessary if training induces a reusable
representation insensitive to finite numerical variation or elapsed compute.
Compare fixed, Gaussian .3, Rademacher ±.3 (same second moment), deterministic
quantization at steps .25 and .5 (straight-through surrogate), deterministic
rank-half channel bottleneck, and balanced randomized horizons (4/8 ticks,
four replicas each of every 8-rollout group, equal exact total ticks).
All intervention suffixes use identical native terminal correctness, prompts,
action uniforms, Adam, proposal counts and base node-ticks. No intermediate
labels or reward shaping. Quantization and mask applied after every tanh;
clean eval removes all interventions (also report retained quant/mask eval,
which changes execution interface). Hard mask selects first half channels,
actual derivative, no new parameters; not a formal mutual-information
bottleneck. Quantization uses STE, not exact derivative of rounding.
Random horizons are independently randomized within each group and not
observed as input. Gaussian/Rademacher applied only during training.

Panel A: replay all 19 qualified archived finite-operation checkpoints
exactly (3000 prefix +1200 suffix). Compare five new modes (Rademacher,
two quantizations, bottleneck, horizon) to archived fixed/noise and
strongest previously measured explicit regularizers. Original prefix
hash and task/action/noise stream checked; exact same heldout banks,
primitive retention, whole graph, local clamp, extended timing.
Panel B: named NAND width2, RPS and minimax width16, and mixed MIN/RPS
width16; three paired seeds42–44; ordinary1800 prefix +1200 suffix.
All seven modes plus explicit Jacobian and detached local consistency
penalties, using the previous registered norm floor .01 and calibration
on 16 copied prefix batches. Additional penalty compute separately
counted. Named mixed operator uses direct mixed balanced training;
not an exact replay of earlier homogeneous-then-mixed schedule.
Named native/deep/irregular tests, whole-gate DAG and extended timing,
retained vs clean quantization/mask. No selection or extra seeds after
outcomes. Decide whether any simple intervention matches noise across
domains, and whether its effect survives removal at inference.
