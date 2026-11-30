# Direct full-output RL versus tiny-task transfer

Four paired seeds per task. Direct RL starts from exact original initialization; loss is group-centered binary reward for the entire output vector. Direct budget matches all counted forward/backward node-ticks of original tiny-NAND training, then extends to 5×. Direct has fewer training proposals because each circuit rollout is much larger. No intermediate labels. Pretrained policies are frozen on the exact same input/output bank.

| Task | Method | Expected accuracy | Greedy exact | Mixed groups (direct) |
|---|---|---:|---:|---:|
| mul | initial | 0.385% | 12/256 | — |
| mul | 1x | 1.440% | 18/256 | 45 |
| mul | 5x | 9.067% | 24/256 | 348 |
| mul | fixed | 0.000% | 0/256 | — |
| mul | noise30 | 99.958% | 256/256 | — |
| pop | initial | 3.097% | 0/256 | — |
| pop | 1x | 3.764% | 0/256 | 232 |
| pop | 5x | 3.811% | 0/256 | 1230 |
| pop | fixed | 17.183% | 44/256 | — |
| pop | noise30 | 99.586% | 255/256 | — |

This is a compute-controlled comparison of learning to execute supplied circuits; the model is not asked to synthesize a multiplication or population-count implementation. Ordinary direct training has nonzero mixed groups, but learns little whole-output competence at even 5× counted compute. No claim that ordinary RL cannot eventually learn.
