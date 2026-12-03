# Eligibility of a pretrained LM for delayed questions about code

Frozen Ouro-1.4B answered every one of the preregistered 768 executable queries on seven-assignment mod-7 programs. We also ran 768 counterparts where the exact register values immediately before the final expression were supplied. Each prompt received one greedy next-token answer over the entire vocabulary. Each changed pair compares two program versions where precisely one earlier literal changed. A pair succeeds only when both distinct answers are correct.

| Input | Individual correct /768 | Changed pairs both correct /192 | Preserved pairs both correct /192 | Six questions all correct /128 |
|---|---:|---:|---:|---:|
| Full program | 107 | **0** | 20 | 0 |
| Verified final registers | 309 | **33** | 51 | 2 |

On 165 of the 192 changed pairs the full-program model gave exactly the same token to both versions. Same-answer controls alone would hide this failure. Supplying the state improved accuracy, but interpreting the final expression itself is a substantial challenge. A downstream failure here cannot be assigned solely to retention or sharing. One deterministic REPL prompt format, two variable renamings, 32 underlying source families. These are 192 correlated counterfactual comparisons. Other prompts, explicit multistep generation or a larger model could differ.

**Decision.** This full-depth panel is a poor first benchmark for proving cached latent competence on this model. Keep the paired evaluation format and identify a native-competent regime before comparing latent and explicit preparation budgets. The oracle-register arm diagnoses task difficulty and would not be an admissible inference method.

Executed via ssh trillium, def-zhijing, one NVIDIA H100, job 1474641, 47 seconds allocation, 22.5 seconds measured script time. Checkpoint rev 574fa66cb8bf5abdc979642d01cf2b79b16bfab1, native default exit, bfloat16/eager, fixed prompt and greedy, 1,536 scored prompts; no training. Base 42b8f01/418e285 concurrent checkout, dirty new gate sources before submission; staged script SHA-256 2bd88c52c8b58508819633c871f62526fff396093274b176cdfb6b56e57b67f9. CUDA peak and token counts in [raw outputs](raw.json). [Plan](PLAN.md) · [Accounting](accounting.txt) · [Summary](summary.json). To reproduce, stage gate.py, gate.sbatch and ../critic/fixtures.json on the GPU host as in the access guide, with the pinned model directory from the pretrained pilot. Run python summarize.py after copying back raw.json.
