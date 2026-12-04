# Track B: state-role and iteration-age mismatch, plus a frozen mean-alignment transfer

Authentic released Kohli 28.52M; local FP32 Apple MPS, no weight updates. Source and published model/data checksums pinned. The existing short 4+4 native panel (142/144 exact) reused for native state interventions, long 8+8 original native126/144 remains unqualified for native interventions. This is a mechanism investigation grounded in raw F12/F13 and prior native commitment results, not a claim of a new universal architecture or universal latch.

## Native reverse-age and distributed rewind

| Intervention | Factual on originally-correct same-semantic A/B /94 | Donor counterfactual on originally-correct differing-semantic A/C /94 |
|---|---:|---:|
| No-op at loop2 | 94 | 0 |
| Native same-age loop2 prefix swap | 93 | 90 |
| Late loop8 prefix transplanted into early loop2 | 1 | 0 |
| Same reverse-age norm matched | 4 | 4 |
| Same reverse-age matched random direction | 0 | 2 |
| Late different prefix edit alone | 94 | 0 |
| Own full 50-slot context rewind at loop8 to loop2 | 94 | 0 |
| Own real suffix-token rewind only | 94 | 0 |
| Own real suffix+PAD rewind | 1 | 0 |
| Full rewind + age2 donor causal prefix | 0* | 90 |
| Full rewind + age8 donor causal prefix | 0* | 1 |
| Suffix+PAD rewind + age8 donor prefix | 0* | 1 |

\* Changed donor alters factual semantics; factual score not expected. All arms complete16 loops. Full-context rewind exact logits equal uninterrupted native loop10 (verified each batch). Direct input donor positive retains valid composition, so full rewind + age2 donor is effectively an ordinary earlier-state restart rather than cheap re-entrant reasoning or a new algorithmic capability. Reverse-age prefix states are not interchangeable even when underlying semantic goal is unchanged; matched random large displacements also fail, so directional age-specific attribution is limited. Norm matching alone does not fix the cross-age interface. No training.

## Actual causal attention and geometry (not an attentional shutoff)

| Native recurrence | PAD attention to causal prefix tokens | PAD attention to real suffix tokens | PAD attention to masked padding |
|---|---:|---:|---:|
| 1 | 59.05% | 40.95% | 0% |
| 2 | 54.38% | 45.62% | 0% |
| 4 | 44.30% | 55.70% | 0% |
| 8 | 56.76% | 43.24% | 0% |
| 16 | 56.17% | 43.83% | 0% |

Actual native eager GPT2 attention outputs, aggregated across 4 layers×12 heads×144 queries; raw per-head per-layer prefix/suffix/padding mass preserved. Attention enabled vs ordinary exact no-op logits parity. The late answer insensitivity to changed prefix is **not explained by simply ceasing to attend to prefix positions**. Weight mass is not causal attribution or value contribution; query/key/value geometry remains a candidate explanation.

| Role | Mean L2 loop2 | Mean L2 loop8 | Mean L2 loop16 | Mean cosine 2→8 | Mean cosine 8→16 |
|---|---:|---:|---:|---:|---:|
| Prefix tokens | 214.03 | 1519.29 | 3615.36 | .5313 | .9972 |
| Suffix tokens | 59.18 | 824.83 | 2767.25 | .3861 | .9782 |
| Final PAD answer | 127.70 | 392.47 | 1330.10 | .7186 | .9220 |

Thus raw hidden norms continue diverging while late direction/readout can stabilize; this is not a formal fixed point or global contraction. Role/iteration age matters and content remains semantically transportable at correct native age. Changing premise while held answer remains fixed is only one task-specific manifestation of a larger compute/retain/compose/revise tradeoff.

## Training-only frozen additive vector external transport

Fitted from exactly 96 training-artifact-only rows per segment depth, excluded heldout prefix IDs, using no ground-truth midpoint in fit: `phase=mean(h2-h8)` and `align=mean(E[own argmax]-h8)`. Separate learned mean shifts, no weight fitting, no test adaptation. Heldout 24 families ×3 histories×2 suffixes; own prefix8 + suffix8 loops, raw final PAD inserted as first embedding in suffix program, therefore **external interface** not native state continuation. The own-argmax embedding norm used for the normalized arm is a scalar output-dependent side channel, not gold, but not yet decoder-free. This is a documented minor implementation detail vs constant mean-normalization language in PLAN; decoder-free norm is tested independently in registered fresh followup, not retroactively substituted into this primary result.

| Interface | 4+4 exact /144 | Both suffixes /72 | 8+8 exact /144 | Both suffixes /72 |
|---|---:|---:|---:|---:|
| Own hard token | 142 | 71 | 142 | 70 |
| Own soft expected embedding | 142 | 71 | 142 | 70 |
| Raw hidden | 103 | 46 | 7 | 3 |
| Norm only | 4 | 1 | 0 | 0 |
| Mean age shift | 118 | 57 | 98 | 47 |
| Age shift + norm | 119 | 58 | 38 | 19 |
| Matched random age shift + norm | 14 | 4 | 2 | 1 |
| Mean embedding alignment | 121 | 59 | 130 | 65 |
| Mean embedding alignment + norm | 127 | 63 | **142** | **70** |
| Matched random alignment + norm | 10 | 4 | 5 | 2 |

The registered long gate PASS (joint success3→70/72, equal hard/soft; random and norm controls near zero). Short gain17/72, but final joint63 vs71 hard, fails within5pp criterion. This is consequential single-handoff evidence that raw representation contains reusable semantic information obscured by its interface geometry, contrary to interpreting every failed raw handoff as missing computational content. Simple global alignment shifts can matter alongside phase/role. Do not infer benefit over hard or soft yet, or generic novelty of mean alignment. Training-only fit norms d4 phase779.50, alignment821.17; d8 phase287.34, alignment375.05. Initial phase experiment 236.70s local MPS, 14,361,600 token-layer ops. Both fit vectors frozen. Fresh multistage constant-norm followup launched only because long gate passed.

## Fresh multistage chained raw continuation with fixed, decoder-free global normalization

Fresh 20 families each 3×8 and 4×8 relations, two distinct histories converging at first midpoint and two changed final suffixes, 80 paths/depth, exact full roots disjoint from original training and old bank, first prefix disjoint from fit/prior family IDs. No refit: prior 96 d8 fit IDs reproduced both phase/align vectors bit-exactly (max error0). Training-only scalar mean own-embedding norm **9.4225530624** applied universally, thus no per-row argmax need in primary fixed-alignment arms. Center-only vector is `align - mean(E[own argmax])`, i.e. subtract native raw train mean; both mean vectors frozen. Per-loop native head readouts collected for audit, not used in decoder-free carry paths. No intermediate truth in forward computation. Ordinary hard/soft use own decoded outputs only. Original model has max sequence position50, no learned positional embeddings, actual full inputs25/33 tokens and every call padded50; no truncation/context overflow. Staged 3/4 calls×8 loops equal direct native24/32 loops in padded token-layer computation (same 4 shared layers). Direct native full input retained as baseline, not lower compute. Raw external carrying changes input-embedding interface, not native recurrent state.

| Method | 3×8 final exact /80 | 3×8 all-stage exact /80 | Dual suffix /40 | 4×8 final exact /80 | 4×8 all-stage exact /80 | Dual suffix /40 |
|---|---:|---:|---:|---:|---:|---:|
| Native full direct (24/32 loops) | 0 | — | 0 | 2 | — | 0 |
| Own hard | 80 | 80 | 40 | 80 | 80 | 40 |
| Own soft | 80 | 80 | 40 | 80 | 80 | 40 |
| Raw | 2 | 0 | 0 | 0 | 0 | 0 |
| Norm-only global constant | 0 | 0 | 0 | 0 | 0 | 0 |
| Age-shift + global norm | 7 | 7 | 3 | 0 | 0 | 0 |
| Random age-shift + norm | 0 | 0 | 0 | 0 | 0 | 0 |
| Fixed alignment unnormalized | **74** | **74** | 36 | 66 | 66 | 33 |
| Fixed alignment + global norm | 66 | 66 | 33 | **68** | **68** | 34 |
| Center-only + global norm | 66 | 66 | 33 | 67 | 67 | 32 |
| Random alignment + norm | 0 | 0 | 0 | 0 | 0 | 0 |
| Alignment + own argmax norm (secondary) | 64 | 64 | 32 | 66 | 66 | 33 |

Native full direct scores at every loop remain at floor: max2/80 on either depth; not a late-overthinking-only explanation. Neither full direct panel solved both final suffixes of any history. Fixed offset creates genuine multistage semantic reusability, with dramatic gains over raw and complete direct native, but strong own-token handoff already solves all 160 paths. Mean centering alone supplies essentially same fixed-norm benefit as mean embedding alignment; not evidence of a special age shift or semantic vector learned by external supervision. Unnormalized fixed align is best on 3×8; global norm slightly better on 4×8. Decoder-free primary alignment fails both locked within5pp hard/soft gate. In 4×8 fixed-global alignment stage counts80→78→76→68, vs raw80→6→0→0; in 3×8 unnormalized alignment80→80→74 vs raw80→0→2. Final equals all-stage exact in every successful alignment arm, consistent with meaningful chain order rather than accidental final answer recovery. First raw 4×8 witness target `[17,42,151,80]`, raw carrier `[17,3,3,3]`, all fixed alignment/center/hard/soft return full exact sequence; native direct settles on irrelevant18 by loop27. First 3×8 witness `[150,38,115]`, raw `[150,3,3]`, unnormalized fixed align exact, normalized variants last168, illustrating norm can damage useful representation.

**Fresh multistage gate FAIL** despite striking practical gains (all-stage0 to66/80 and68/80). No training, no further experiments. Local MPS132.70s, total measured8,345,600 padded token-layer operations across all arms and shared prefix/fit diagnostics; per individual equal-depth native direct and staged path 4,800/6,400 token-layer ops, output-head audit overhead excluded. The prior single-handoff long success does not establish an advantage over explicit hard/soft or a universal stability-composability method.
