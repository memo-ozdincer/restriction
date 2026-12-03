# A calculation can remain perfectly correct while losing its ability to resume

[Plan](PLAN.md), [delay panel](results.json), [full raw paths](traces.json.gz), [graded cycle panel](cycles.json), [full graded paths](cycle_traces.json.gz). Frozen same original 32-wide hard-tied recurrent attention checkpoints, exact original NumPy forward and independent symbolic permutation oracle. No modified weights or hidden state injection. Data distribution deliberately changes during the delay; this is a capability diagnostic, not ordinary inference or a new training method. Initial run and follow-up each only a few seconds on local CPU. Sources and model hashes preserved; original no-delay paths exactly match prior implementation.

## Raw case: correct 15, correct 15, correct 15 ... but no longer usable 15

Seed43 CE t600, heldout 8-key single-cycle test0. Original start2, map `2→15→1→3→0→13→10→6→2`. The original four-hop task succeeds `[15,1,3,0]`.

At hop1 the model reaches15 correctly. Temporarily swap successors of keys2 and15 to create a legal fixed point at15, leaving all other records unchanged. Run the same original tied block repeatedly, then restore the original map. Exact required suffix after the delay remains `[1,3,0]`. The entire observed trajectory:

| Native delay | Decoded trajectory | Correct resumed suffix? |
|---|---|---|
| none | `15,1,3,0` | yes |
| 1 fixed update | `15,15,1,3,0` | yes |
| 2 fixed updates | `15,15,15,1,3,0` | yes |
| 4 fixed updates | `15,15,15,15,15,15,3,10` | no (first five right) |
| 8 fixed updates | `15,15,15,15,15,15,15,15,15,15,15,1` | no (first nine right) |
| 16 fixed updates | all20 predictions 15 | no (first17 right) |
| 8 updates through original cycle | `15,1,3,0,13,10,6,2,15,1,3,0` | yes, all12 right |

Exact same key15 at equally aged boundary, actual computation under same weights and row encoding, identical subsequent original input. Yet former computational state cannot move. A native static policy never has to leave a fixed point if table cannot change, so learning an absorbing representation could be entirely valid for its actual training objective. This is evidence of a learned limitation in **computational liveness when context changes**, not evidence of defective static-task optimization. In full cycle the model has to keep producing distinct answers rather than maintain one for many steps.

Primary matched native pair (all 12 saved runs, including t0 duplicated by CE/RL): among 2649 events with unchanged base correct and both delay endpoints decoded correctly, only full-cycle suffix correct1791, stationary alone2, both correct10, neither846. Long16/11 after an extra16 loops both mostly fail (273/285); this long bank cannot distinguish mechanisms well because raw lifetime already limited. Do not select by native or OOD performance.

## Graded legal-cycle refinement: same number of loops and same endpoint, different number of distinct values

All shortened cycles are formed by exactly one legal successor transposition, preserving native observation format and row count, then restoring original table. At lengths1,2,4,8 each native task executes exactly **eight additional updates**, starting and finishing at the same current key and then receiving identical future inputs. Shortened cycle arms 1,2,4 all modify two records; full cycle original table is a context-change negative control. Different altered contexts may have different distributions; cannot fully isolate count of unique states as a causal variable.

Deduplicate t0 shared between CE/RL. Restrict to 1558 checkpoint/example events where the original native path is entire correct AND **every single delay tick** in all four conditions was actually decoded correctly. After this strict matched conditioning, count entire resumed suffix correct:

| Distinct values visited during delay | Suffix correct / 1558 |
|---:|---:|
|1|5 (0.32%)|
|2|694 (44.54%)|
|4|1106 (70.99%)|
|8|1142 (73.30%)|

All endpoint-correct subset (1628 events), corresponding 6/707/1126/1175. Including duplicate t0 condition counts, all-delay-correct n2226, 8/998/1563/1626. The graded effect within one-swap shortened arms substantially weakens the explanation that *any* dynamic context change causes failure; but which records change and how often the model revisits those changes still differs. The result is not merely hidden-state age as measured in loop count. It is also not a universal monotonic law: individual exceptions/long bank failures fully retained. The short native panels have little extra physical-time uncertainty and are stronger discriminants than long bank (only twelve fully matched dedup examples).

**Decision:** a miniature training experiment is now warranted, not additional frozen seed scaling. Change only native short task distribution to include actual brief waiting-and-release events, compare terminal-only original training and same-sized irrelevant event control; test whether unassisted computation remains live after longer waits, while retaining ordinary static capability. The specific protocol is not claimed novel in light of prior recurrent aging and nonstationary training; the hypothesis emerged from our own graded diagnostic. Keep a clear distinction between new dynamic-task capability and static OOD generalization.

## No-self-loop follow-up: two equally long, locally matched identity detours

Council critique explicitly anticipated that fixed-point training could legitimately favor an absorbing convention. We therefore tested two 16-step tapes over exactly the same legal forward/inverse table pair:

- A `++----++++----++` (5 distinct visited values including start)
- B `++++--++------++` (7 distinct visited values including start)

Both have identical sign counts, identical counts of all sign trigrams and identical first/last two signs, no fixed-point transition, execute the exact same original 16 extra recurrent calls and return to the original semantic key with identical subsequent original data. The same two actual table versions are used, not different changed records across conditions. Existing model sees dynamic public map at each step, not an immutable composed program; next experiment could train on native streamed opcodes instead, with same readout goal. [Registered protocol](PLAN.md), [raw counts](tapes.json), [actual trajectories](tape_traces.json.gz).

Native 8-key/4-hop bank, dedup t0, among 385 matched events with correct native base and both correct returned keys, resume entirely correct A73 vs B115. In 170 stricter events where **both every delay output correct**, A52 vs B83 (21 A-only,52 B-only). 16-key/11-hop long bank, both every delay correct in42 events; both arms resume4 (2 unique each). Thus a directional effect survives without stationary steps on shorter tasks, but is less extreme and not universal; the longer bank is not informative about the direction. Residual confound: long-range order of repeated table/context switches and actual visit structure covary, despite locally matched signs. This is not proof that number of distinct values causally determines liveness.

Individual raw case seed43 CE t600, item7. Both native detours execute all seventeen initial outputs correctly and return to9; same required remaining suffix `[0,13,3]`:

- A: `9,0,13,0,9,15,7,15,9,0,13,0,9,15,7,15,9` → observed suffix **`0,9,9`**.
- B: `9,0,13,3,8,3,13,3,8,3,13,0,9,15,7,15,9` → observed suffix **`0,13,3`**.

In this case, even the first step after detour is correct for both. The difference surfaces only on the second resumed step. This is a more compelling witness of path-dependent latent computational lifetime than a fixed-point example alone. No selector or intervention trained here.

## Decisive alternative explanation: residual magnitude, not a new semantic principle

The two individual cases motivated inspecting actual attention and residual updates. [Raw per-head execution trace](individual_attention.json), reproduced exact original predictions (initial implementation named inspect.py shadowed Python stdlib; renamed trace_attention.py, no result was produced by failed invocation). Case0 after fixed8 wait has query norm23.79, compared with11.38 after true8-cycle. On the first resumed operation both versions still attend the current true key's row in two heads at approximately .99/ .97 vs1.00/.99. Residual update norm10.0 vs8.8. Yet the larger state remains decoded as old15, whereas smaller state moves1. At fixed16 the query grows to38.5 while update norm stays ~10. Case7 tape A vs B at the second resumed call: pre-query norm21.5 vs11.9, update norm9.7 vs11.8. Attention alone does not establish causal access, but the observation strongly motivates a scalar alternative.

The [registered scalar control](PLAN.md) rescaled only the norm of the **entire existing query**, keeping its direction, weights and all future inputs unchanged. Neither the target nor expected hidden representation supplied. This is a frozen diagnostic, explicitly **not** another proposal to use normalization as a novel training method. Dedup9 unique checkpoints, 1868 matched examples where base and both delay executions correct at every tick up to return. Every rescaled seam remains correctly decoded.

| Existing query at resumed computation | Exact entire remaining suffix correct /1868 |
|---|---:|
| Original no-delay |1868|
| Actual fixed8 |8|
| Actual full8-cycle |1275|
| Fixed8, only magnitude matched to no-delay |1716|
| Fixed8, only magnitude matched to full-cycle |1332|
| Full-cycle, only magnitude enlarged to fixed8 |18|
| Full-cycle, only magnitude matched to no-delay |1579|
| Fixed8 identity scalar |8|

Raw case0 fixed8 `[15,15,1]` becomes exact `[1,3,0]` simply reducing norm23.79→8.40 or11.38. Conversely working full-cycle becomes `[1,1,1]` when enlarged from11.38→23.79. [Counts](scale_control.json), [all traces](scale_raw.json.gz). This is compelling causal evidence that scalar state magnitude is a major contributor to that striking liveness failure, compatible with known pre-LN residual accumulation, rather than a new complex latent algorithm. It does not imply norm always determines correct continuation: there are residual failures at equal norm and many parts of latent state not measured.

The same control on no-self-loop tapes (170 strict paired events): native A52, B83; both matched to no-delay magnitude A125, B136; reciprocally swap their magnitudes A61, B61. [Counts](tape_scale.json), [raw](tape_scale_raw.json.gz). A residual 11-event difference at a common norm remains; no claim of a pure directional advantage. Much of the graded semantic-history effect is accounted for by learned residual magnitudes. **Downgrade as a flagship original method**. The scientific discovery is that correct readouts can persist while the update-to-state ratio collapses, and that actual computation histories produce very different magnitudes. Do not go back to generic normalization or noise training just because it would solve this artifact. Use a model/setting in which this simple scalar alternative is not the dominant explanation before attributing a failure to semantic compositionality.
