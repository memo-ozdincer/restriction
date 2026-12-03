# A CPU baseline for selecting learned linear circuits

A single AVX-512 GFNI kernel takes an arbitrary 8×8 binary matrix and eight 64-bit input planes, and returns the transformed planes in the same layout. Each call processes 64 independent binary inputs per block. The code pays for both byte permutations. It uses the affine instruction once to transpose the data within tiles and once to apply the target matrix. Every generated straight-line program uses the same interface and the compiler can optimize its entire bulk loop.

Across 100 eight-wire targets on one pinned AMD EPYC 9655 core, the universal kernel beat the fastest independently profiled Boyar–Matthews–Peralta candidate on every target at every tested batch size. Each score below is a mean over targets of median held-out nanoseconds per block. Each family selected its candidate using six profiling rounds, then used six additional rounds for evaluation. The data buffers are reused. Synthesis, compilation, and startup are excluded.

| Blocks per call | Universal affine | Classical XOR synthesis | Learned and locally rewritten CNOT |
|---:|---:|---:|---:|
| 1 | 1.776 | 2.849 | 2.936 |
| 32 | 0.454 | 1.122 | 1.071 |
| 4,096 | 0.497 | 1.128 | 1.076 |

For wider maps we partitioned the matrix into 8×8 tiles, shared input packing across outputs and combined tile products by XOR. The matrix-specialized affine kernel omits zero tiles. On the 52 published matrix labels (49 distinct maps, 16 or 32 wires), it beat every available individually profiled XOR family on 45/52 labels at both batch sizes. Here the learned comparator used the fixed-pivot screened layouts. Supplied circuits could be matched for 16 labels. Separately, the specialized kernel beat all the XOR families for each of nine analytic constructions. All results concern linear transforms in the given layout on this processor.

| Published panel, ns per block | Specialized affine | Runtime matrix affine | Shared XOR expressions | Learned hybrid |
|---:|---:|---:|---:|---:|
| 32 blocks | 2.174 | 2.275 | 5.469 | 5.795 |
| 4,096 blocks | 3.030 | 3.038 | 6.922 | 7.104 |

Eight-wire cases were checked against all 256 input values and random words. The universal function also passed zero, identity and singular controls. Every wider emitted candidate was verified on the complete linear basis plus nine random blocks. Scripts and outputs retain row-level selections, ordered raw repetitions and compiler details.

Run build.py with an empty staging directory, then submit job.sbatch from that directory after copying the benchmark and job script. For the wider panel use wide.py, wide_bench.py and wide.sbatch. Inputs are reconstructed from the archived selection_native, selection_review and selection_applications studies. The manifests record the generated inputs. Trillium CPU jobs 3013321 and 3013347 completed under def-zhijing. Scratch staging directories are /scratch/memoozd/rrl/selection-gfni-820193 and /scratch/memoozd/rrl/selection-gfni-wide. The preregistration and full outputs are alongside this file.
