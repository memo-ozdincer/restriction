# Reality check: dynamic neural computation and alleged common-mode drift

No experiment was launched for this assessment. Sources: [native premise-change raw/results](../../experiments/frontier_dt_premise_change_20261203/RESULTS.md), [architecture](../../experiments/ut_published_progressive/vendor/dt_net_1d.py), [residual block](../../experiments/ut_published_progressive/vendor/blocks.py), [W2 paired checkpoints](../../experiments/paper2_deep_thinking_w2_20261203/RESULTS.md).

## 1. What exact scaling currently means

At already-solved age W, all corresponding roots qualify. Median persistent **additional** ticks (failed case censored W+1). R=W-j is number of changed output bits; j zero-based.

| Width64 model | W | R | Carry ticks | Full modified-input restart ticks | Full restart / carry |
|---|---:|---:|---:|---:|---:|
| Progressive |128|16|6|39|6.500×|
| Progressive |512|64|24|153|6.375×|
| Ordinary |128|16|16|105|6.5625×|
| Ordinary |512|64|59.5|450|7.5630×|
| Progressive |128|64|22|38.5|1.750×|
| Ordinary |128|64|60|106.5|1.775×|

For late edits at fixed fraction, width increases 4×, progressive carry time increases **exactly 4×** (6→24), reset 3.923× (39→153); ordinary carry 3.719× (16→59.5), reset 4.286×. Similar constant-factor speedups, not improving asymptotic scaling. For matched affected suffix R=64, increasing W 4× changes carry from progressive22→24 (one 128-bit failure), ordinary60→59.5; supports finite dependency-local latency, but sample is not large or asymptotic proof. Public width400 at W128 R16 gives 9 vs48 (5.333×), no width-matched training comparator.

**Source reality:** DTNet1D.forward concatenates hidden and input recall, runs a full spatial convolutional block, then full head, every tick. Kernel3 recall and two two-convolution residual blocks imply receptive radius ≤5 positions per recurrent tick, head radius≤3; no learned skipping, no event queue, no sparse kernel. For fixed model width C, dense recurrent work Θ(W C²) per tick. If carry needs Θ(R) ticks and reset Θ(W), whole-width compute Θ(W R C²) versus Θ(W² C²), **not O(R) dynamic algorithm work**. At fixed edit fraction R∝W, both remain quadratic work; at fixed R, carry work still grows linearly with W, though latency ticks may be constant. Explicitly emitting R altered bits has Ω(R) output lower bound. For prefix XOR, exact classical update simply complements the suffix of the previous correct output; O(R) work, O(1) lazy representation (if query semantics allow), or O(log W) parallel scan from scratch. Cannot claim algorithmic speedup vs this from a full neural restart comparison.

## 2. Matched remaining-dependency control (next assay before any training)

The faithful cold reset asks the model to recompute an already-known untouched prefix. The informative comparison holds the known prefix fixed for *every* method:
- Full cold modified-input reset and full warm carry, same frozen model/readout/no-op, same initial solved state and same edited inputs.
- **Suffix-only native reset**, with original correct prefix carry b=y[j−1] as an additional first legal bit (prepend b to edited suffix and discard the extra output bit; for j=0 use normal full input). This computes exactly the same changed target with the same architecture; only the unneeded dependency prefix is removed. Account for crop/concatenate/readout, explicit output, and handle very short suffixes as predeclared OOD controls. Alternative mathematically equivalent suffix reset plus global XOR b is a useful classical reference.
- Exact classical suffix invert; compare elapsed latency and logical work separately on same machine, no GPU parallelism fiction. Preserve old answer read cost, visible-output convention, memory/cache costs.
- Use fixed R independently of W (e.g. W128 and512 at R16,R64) and fixed W across R, matched root pairs, input direction 0→1 and1→0. Record both cases where carry beats suffix-only reset and where it fails. No-op prefix preservation alone does not mean hidden states or work outside changed suffix were unchanged.

Advance only if carry matches exact suffix output and beats *both* full and dependency-matched native resets in additional time **and measured active work**, not merely first-correct tick. Beating classical XOR update is not a sensible frontier claim in this toy. A genuine learned dynamic algorithm consequence would require native resource savings despite stronger comparator or automatic discovery of reusable/sparse update behavior on a nontrivial domain.

## 3. Common-mode drift is a hypothesis, not unification

TAC actual optimizer motion is a direction in parameter space; Kohli phase/alignment interventions concern residual representation interface; Deep Thinking input recall changes a true premise in a fixed-weight state machine. There is no identified common coordinate or causal law across all three. DT data contain output error masks, not full hidden states or local edit-to-state Jacobians. The single root2876 shows aged ages64/128 maintain all old suffix bits despite edited input, whereas age16 recovers and modified reset succeeds at38. That is finite behavioral hysteresis, not proof of an absorbing state, common-mode drift, ignored input, or even hidden invariance. 191/192 settled observations revise; no-op stability and revision can coexist.

A cheap discriminating hidden-state assay would first preregister fresh root/position/age panel (report selected root separately). Compare hidden edited-vs-no-op differences per position/time, output margins, preactivations and local response of native recall convolution; match input edit magnitude, same x-new reset, and both edit directions. An edit-site **localized native state refresh** (replace fixed window of h around edit with same positions from native x-new projection, or age-matched clean state only if cost charged) versus equally sized/norm random or no-op patch, and training-only global centering direction, can distinguish local transition gating from global phase offset. Show held-out rescue without unaffected-prefix corruption, and require that global correction beats support/norm controls if claiming common-mode. Do not optimize around selected root or infer causal subroutines from cosine. No GPU/training without effect and qualification.

## 4. Dynamic graph assay with a real consequence

Recommended domain: exact single-source shortest paths / reachability under sparse directed-edge insertions, deletions or weight changes, using standard static graph tasks first. A graph GNN/recurrent model must qualify on fixed untouched graphs and on edited graphs from ordinary reset before dynamic experiments; use released native architecture/checkpoint if available, otherwise register new training separately. Static pointwise distance labels or terminal verified path (not annotated affected nodes) suffice. Do not rely on only easy append-only edits or an oracle impact region.

Register disjoint graph families, sizes n=128,512,2048+ and fixed sparse-degree distributions, then crossing:
- bounded genuinely local affected set Δ vs increasingly large cascades;
- both insert/invalidate actions, fixed edit sequences, no resetting between updates;
- same exact all-node distances or single target query answer with path verifier, and identical output materialization/caching rules for all methods;
- exact no-op under unchanged graph, query changes and reversions, native cold reset to edited graph, warm carry, suffix/affected-region recompute *without giving oracle impact masks to neural-only method*.

Strong classical controls: full BFS for unweighted or Dijkstra for weighted; incremental insertion queue from previous distances, deletion/weight-increase invalidation based on all current valid predecessors then frontier relax/recompute; verify every maintained state and use full recompute if repair fails, fully charge fallback. For arbitrary edit batches a validated standard dynamic solver is preferable to an improvised weak baseline. Include an oracle affected-region lower-bound diagnostic, not a deployable comparator. Count edge relaxations, actual active edge/node operations, cache/graph/selector memory, wall time, and verifier/fallback overhead; sparse graph GNN but dense all-edge message passing at each tick still costs Ω(E). A learned scheduler must discover activity from input/state, not be handed active masks that the classical baseline could exploit.

Proposed go/no-go (predeclare exact budgets on validated baseline before seeing neural outcome): ≥99% exact changed-graph whole result on every held-out graph-size/edit-family panel with no-op preservation ≥99%, matched cold reset qualifies; warm model at least 2× lower median **end-to-end per-edit work or latency at matched hardware** than strong incremental classical solver on two largest sizes and both local/cascade families, with upper tail not hiding falls back (charge all) and empirically improved work scaling at fixed Δ as n grows. If no sparse execution, or win only relative naive full reset, or errors concentrated exactly in unsupported deletion cases, no algorithmic-speedup claim. If only neural warm vs cold speedup, report incremental competence not breakthrough. A different meaningful outcome is learned generalization of a verified sparse update schedule across unfamiliar graph distributions with no mask supervision, even if classical remains faster; label that distinctly.

No launch. Recommend dependency-matched frozen parity control / hidden state diagnosis only if the team values mechanistic geometry; for practical algorithmic consequence, qualify real dynamic graph benchmark and strongest incremental solver before model intervention.
