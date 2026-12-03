# Tier 2A — Compile before selection; portfolio engineering

**Disposition:** package the demonstrated engineering result; do not make this the main RL research program. Owner F28/F30/F34. Conditional future experiment only after measurable downstream benefit and strong rivals. [Primary integrated paper material](../COMPUTATIONAL_CONSEQUENCES_2026-12-03.md), [transfer](../SELECTION_TRANSFER_2026-12-03.md), [selection and certificates](../SELECTION_CONSEQUENCES_2026-12-03.md).

## What survived

On locked fresh100 GL8 matrices, frozen actual AlphaCNOT, exact functionality on all256 input assignments per returned circuit:

| Method | Gates | Calls | Warm CPU seconds |
|---|---:|---:|---:|
| 50 raw proposals |18.83|111379|11.10|
| 50 raw proposals, compile winner |18.31|111379|10.24|
| 8 proposals, compile winner |18.90|17982|1.52|
| 8 proposals, compile all then select |18.26|17982|2.17|

Compiler cold startup adds1.43s. 6.2× fewer neural calls at comparable locked compiled quality; not a global optimum claim. Across35/100, even all tied raw shortest drafts miss the best compiled eligible candidate. Gold007 raw21→21 vs22→18. Larger 108 public 9/12/15-wire maps: eight screened residual drafts 32.00 gates vs50 proposals with eight compiled finalists31.93, 13,631 vs81,511 calls; model only solves eight-wire residual, all outer gates charged. This is a screening tradeoff, not exact equivalence.

## What a winning trajectory tells us

On clustered TSP50, finishing all eight tours recovered a better result than finishing any initially shortest draft on 22/64 instances, compared with 6/64 on uniform instances. One winning tour began last and overtook its rivals on move 14. Choosing which draft to finish from its first move then lost to shortest-first on fresh clustered instances at equal work. On SATLIB, freezing the starting assignments and changing only the continuation seed reversed nine of the thirteen apparent wins. This replay is a useful control whenever a rare hit is used to select a starting state for further practice. [Tour trajectories](../experiments/selection_transfer_tours/README.md) · [Equal-work racing](../experiments/selection_racing_tours/README.md) · [SAT replay](../experiments/selection_sat_transfer/README.md).

Two cheaper controls also belong in the package. Allocating extra proposals where early drafts agreed lost to six proposals everywhere on held-out CNOT and clustered TSP. On 1,024 fresh circuits, retrying after failure solved 1,012, versus 995 for probing four branches and choosing by learned compiled cost. [Budget allocation](../experiments/selection_allocation/README.md) · [First-gate training and retry](../experiments/selection_training/README.md).

## Why not continue blindly

- Actual GL8 terminal compiled-cost training failed against frozen portfolio even with many real ranking reversals (23→23 advantage−1.134 vs25→17 +1.134). Do not assume diversity collapse caused this; measure it if testing best-of-K training.
- Local learned CNOT macros: 439/448 beat matched local classical PMH but global scheduler exceeded stronger direct classical baseline. The recent closure, local rewrite, dynamic frames and larger late-branch controls failed.
- LKH produced shorter tours on average. At the primary SAT flip budget, two ranked neural starts solved 29/56 formulas, matching one ranked uniform start. CaDiCaL solved all 56.
- Backend selection is physical-hardware specific: fewer CNOTs can mean more ARM instructions or AMD bytes. Classical XOR synthesis beats tested neural alternatives on mean size, generic GFNI beats eight-wire profiled classical portfolio on actual AMD execution. On 52 wider public labels (49 distinct maps), the specialized affine kernel beat every available profiled XOR family on 45 labels at both batch sizes. [Native timing and verification](../experiments/selection_gfni/README.md).

## Code, artifacts and packaging

| Work | Existing code and evidence |
|---|---|
| Frozen compiler-first | [Method](../experiments/consequence_circuit/README.md), [timer](../experiments/consequence_circuit/runtime.py), [locked paths](../experiments/consequence_circuit/confirm.json) |
| Larger screened layout | [Scale report and runner](../experiments/selection_scale/README.md), [independent audit](../experiments/selection_review/README.md) |
| Actual terminal training | [Registered plan](../experiments/consequence_council_20261203/compiled_reward/PLAN.md), [runner](../experiments/consequence_council_20261203/compiled_reward/run.py), [results](../experiments/consequence_council_20261203/compiled_reward/RESULTS.md) |
| Backend and controls | [native](../experiments/selection_native/README.md), [GFNI](../experiments/selection_gfni/README.md), [SAT](../experiments/selection_sat_transfer/README.md), [TSP](../experiments/selection_racing_tours/README.md) |

Publication package: pin frozen weights/revision; exact verifier; reproduce all four locked selection controls, classical PMH/vector rival, timing incl startup, memory and actual calls; show rank inversion cases and failure tails. Package jointly with complementary lower bounds if coherent, but keep claims independent.

## One conditional frontier bet

Only if a suitable larger practical domain (e.g. benign kernel/compiler optimization or large circuit synthesis) has a fast stable finisher and meaningful draft basin diversity: test best-of-K **portfolio objective** vs expected-single score and success-only compiled-draft learning. All arms generate same K, finish all candidates equally, same correctness, compare actual native inference portfolio at fixed end-to-end wall, verified quality and diversity of completed solutions. Use replay of fixed proposals first to separate downstream variance from real basin value. Do not use security/vulnerability tasks. If a strong classical or compiled frozen portfolio wins, cull. The current report establishes no cause for the failed training and no general NP-hard advantage.
