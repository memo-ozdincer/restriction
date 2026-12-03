# Opaque self-relabeled starts: final bounded test

## Feasibility from frozen raw trajectories

Prior direct16 weights (terminal-reward continuation of CE) frozen. On64 independently keyed 64-map tasks, zero fully correct original maps. At age63, all64 decoded donor maps wrong as original permutation, all64 nonbijective; donor own row correctness43.066%, rank range4–15, median11, mean9.96875 addresses out of16. Relabel goal f∘own(g) rather than f∘true(g) on exact same frozen h and untouched new primitive. Current final output has40.82% correct rows vs true,67.77% vs own interpreted map; true0/64 whole, relabeled5/64 whole. Targets differ on56.93% rows; not merely relabeling already correct programs or constant pseudo outputs. Gate passed all predeclared criteria.

Raw witness index7 (see `relabel_gate_raw.npz`):
- Model-owned donor map: [15,3,6,11,3,4,15,2,3,9,11,0,12,15,14,5]
- Actual original donor map: [7,10,6,8,4,13,15,2,3,9,11,0,12,1,14,5]
- Fresh independent primitive: [15,7,5,3,12,9,0,8,6,4,10,2,1,14,11,13]
- Native final readout: [13,3,0,2,3,12,13,5,3,4,2,15,1,13,11,9], exactly f∘own and not f∘actual.

This is a real alternate, deterministically checkable task with an opaque *incorrect* computed operand. It neither solves the original task nor provides an intermediate oracle. A stationary donor is crucial for the causal test: otherwise the model could make its own target easier by changing decoded donor state.

Prior-art: [Hindsight Experience Replay](https://proceedings.neurips.cc/paper_files/paper/2017/hash/453fadbd8a1a3af50a9df4df899537b5-Abstract.html) learns from alternative achieved goals, and [Hindsight Task Relabeling](https://arxiv.org/abs/2112.00901) extends that principle to task relabeling. Here the target is new unknown output of an independently sampled primitive applied to the model's own interpreted *start*, not simply a previous achieved final goal. Strong adjacency; no novelty claim from relabeling itself.

## GPU result: more reward, worse real computation

The fixed donor was genuinely poor: over32,000 donor programs, only175 original whole maps correct (0.547%), only179 decoded maps valid permutations (0.559%). Mean interpreted image rank10.15875/16; same donor/prefix and independent next-map stream used in both arms. All 16,384,000 terminal proposals per donor arm. Exact scalar audit verifies identical donor inputs/maps and newly defined final targets on all10 sampled updates.

| training arm | reward successes | mixed groups | last50 correct query rows/1024 | last50 correct original query rows/1024 |
|---|---:|---:|---:|---:|
|True terminal suffix|7,505,664|53,268|478.02|478.02|
|Relabel own opaque start|14,176,340|94,029|938.16|462.08|
|Ordinary direct32|11,449,920 /11,468,800|2,194|1023.74|1023.74|

The relabel arm roughly doubles the quantity of successful terminal reward proposals and increases mixed groups by76.5%; it learns the *altered* semantic transition, yet fails to transfer it to real native tasks. Ordinary direct32 uses fewer proposal groups and has near-saturated reward, but reliably improves actual task.

All evaluation cases have independently varying key sets and altered-last-map pairs. Whole-function exact native, denominators64:

| actual task | true-suffix | relabeled start | ordinary direct32 |
|---|---:|---:|---:|
|n16 L4|57|4|64|
|n16 L8|2|0|64|
|n16 L16|0|0|64|
|n16 L32|0|0|63|
|n16 L64|0|0|54|
|n64 L4|22|0|64|
|n64 L8|0|0|63|
|n64 L16|0|0|61|
|n64 L32|0|0|55|
|n64 L64|0|0|30|

All exact native cases in this table also solve the changed pair. Every arm's explicit own discrete score-swap carry solves all64 cases at n64 L64. Thus no intrinsic generalization or inference efficiency gain; no large gate launch.

Matched donor arms execute1,984,000 frozen block forwards +32,000 train block forwards/backwards and32,000 frozen decodes each. Direct32 executes694,400 train block forwards/backwards; approximate 3× backward-inclusive cost 2.083M vs2.080M units, direct32 also computes unused intermediate readouts in inherited call path. Actual GPU training wall seconds: true suffix15.83, relabel14.60, direct32 15.23. Same wall and approximate cost, direct32 dominates. Existing frozen direct16 baseline at n64 L32 23/64 independent keys, n16 L16 and n64 L16 64/64. New direct32 is materially better even with fewer proposals than donor arms.

Slurm1479402, H100/def-zhijing/debug, elapsed1m24, exit0. Full results fetched. Immutable donor hash unchanged each arm. Independent verifier validates exact raw final labels and pseudo labels; initial audit helper failed NumPy list index, fixed array conversion (failure log retained; no change experimental data). No jobs remain.

## CULL

This is a strong negative, not a novel method: merely creating more reward-informative gradients on model-defined states is insufficient. Correctly implementing a continuation of an *incorrect* decoded state can distinguish a new easy task from the original true task, but teaching that behavior here destroys the model's useful native semantics. Prior raw witness showed a future head could correctly query despite an incorrect own readout; forcing its readout-defined interpretation may remove precisely that corrective latent information. This is a plausible mechanism, not proved by the aggregate experiment. Also frozen donor distribution and detached credit may be important; both donor arms fail, so don't generalize to all hindsight relabeling. The budget-matched ordinary longer-program baseline does what we wanted substantially better. **No further launches.**
