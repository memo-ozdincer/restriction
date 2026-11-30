# Recurrent warm-start from archived competent MLP

All four previously ordinary MLP checkpoints loaded without selection. Appending a zero trainable recurrent matrix preserved all 350,356 state-action distributions bit-for-bit. Fresh Adam in all arms; matched same root, terminal reward, action and noise streams; one-tick MLP continuation is a native-step-matched contextual architecture control, not an internal-compute match.

| Seed | Frozen native moderate H64 | Frozen nonrep H64 | Recurrent ordinary | Noise .1 | Noise .3 | MLP continuation |
|---:|---:|---:|---:|---:|---:|---:|
| 42 | 89.91% | 6.91% | 7.10% | 9.78% | 8.66% | 6.00% |
| 43 | 79.83% | 8.31% | 5.81% | 11.48% | 7.76% | 9.56% |
| 44 | 94.94% | 18.36% | 18.08% | 16.78% | 18.85% | 19.37% |
| 45 | 84.95% | 26.36% | 25.61% | 26.49% | 26.28% | 26.89% |

| Endpoint | H32 | H64 | H128 | Cap10 entry H64 | Train moderate H64 | Heldout moderate H64 |
|---|---:|---:|---:|---:|---:|---:|
| frozen | 11.60% | 14.99% | 15.75% | 21.07% | 87.40% | 19.20% |
| ordinary | 10.94% | 14.15% | 14.94% | 18.82% | 87.22% | 16.23% |
| noise10 | 10.53% | 16.13% | 17.23% | 21.46% | 89.59% | 14.57% |
| noise30 | 10.73% | 15.39% | 16.74% | 22.22% | 89.94% | 19.15% |
| mlp | 11.88% | 15.46% | 15.92% | 19.96% | 89.90% | 19.11% |
