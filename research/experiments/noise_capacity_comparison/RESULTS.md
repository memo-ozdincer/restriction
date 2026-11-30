# Width, supervision and architecture comparisons

Each entry is native six-tick expected accuracy / held-out irregular 256-leaf expected accuracy (%). Three seeds unless untied (two). Four paired objectives. Width changes compute and parameter count; the within-width intervention is matched.

| Domain | Width | Parameters | Ordinary RL | Noise RL | CE | Noise CE |
|---|---:|---:|---:|---:|---:|---:|
| nand | 2 | 22 | 99.9 / 81.7 | 100.0 / 100.0 | 99.9 / 80.7 | 99.9 / 99.9 |
| nand | 4 | 58 | 85.7 / 64.0 | 85.7 / 82.3 | 83.9 / 66.4 | 83.6 / 83.5 |
| nand | 8 | 178 | 100.0 / 76.8 | 100.0 / 100.0 | 100.0 / 77.4 | 100.0 / 100.0 |
| nand | 16 | 610 | 100.0 / 76.2 | 100.0 / 100.0 | 100.0 / 81.8 | 100.0 / 100.0 |
| nand | 32 | 2242 | 100.0 / 79.3 | 100.0 / 84.4 | 100.0 / 90.7 | 100.0 / 99.5 |
| minimax | 2 | 29 | 71.9 / 66.0 | 73.9 / 76.8 | 75.0 / 70.7 | 72.4 / 73.4 |
| minimax | 4 | 71 | 91.3 / 87.4 | 91.4 / 92.1 | 99.8 / 92.3 | 99.8 / 99.9 |
| minimax | 8 | 203 | 100.0 / 77.0 | 100.0 / 100.0 | 99.9 / 84.3 | 99.9 / 99.9 |
| minimax | 16 | 659 | 99.7 / 49.5 | 100.0 / 97.9 | 100.0 / 73.0 | 100.0 / 98.2 |
| minimax | 32 | 2339 | 100.0 / 82.9 | 100.0 / 93.7 | 100.0 / 62.9 | 100.0 / 88.6 |
| sets | 2 | 34 | 57.8 / 54.7 | 61.5 / 61.8 | 55.4 / 51.9 | 49.1 / 47.6 |
| sets | 4 | 80 | 79.3 / 75.2 | 88.8 / 89.4 | 99.4 / 93.3 | 99.5 / 99.5 |
| sets | 8 | 220 | 85.8 / 75.7 | 88.2 / 89.5 | 99.8 / 76.8 | 99.8 / 88.1 |
| sets | 16 | 692 | 88.3 / 67.4 | 100.0 / 97.4 | 100.0 / 85.9 | 100.0 / 98.9 |
| sets | 32 | 2404 | 99.9 / 51.5 | 100.0 / 87.3 | 100.0 / 51.3 | 100.0 / 83.9 |
| rps | 2 | 27 | 44.7 / 29.8 | 40.5 / 28.0 | 40.8 / 33.3 | 36.3 / 33.5 |
| rps | 4 | 67 | 99.7 / 46.6 | 99.3 / 82.3 | 99.8 / 58.8 | 98.8 / 99.1 |
| rps | 8 | 195 | 99.8 / 53.9 | 99.9 / 58.7 | 99.9 / 55.1 | 99.9 / 96.1 |
| rps | 16 | 643 | 100.0 / 71.9 | 100.0 / 98.0 | 100.0 / 96.0 | 100.0 / 90.3 |
| rps | 32 | 2307 | 100.0 / 80.9 | 100.0 / 95.6 | 100.0 / 91.3 | 100.0 / 97.3 |
| tropical | 2 | 34 | 49.4 / 43.4 | 51.5 / 46.8 | 55.4 / 48.8 | 53.9 / 51.0 |
| tropical | 4 | 80 | 85.0 / 55.1 | 81.8 / 65.9 | 89.9 / 57.1 | 86.3 / 81.4 |
| tropical | 8 | 220 | 90.4 / 46.5 | 86.9 / 61.9 | 98.4 / 51.3 | 97.1 / 81.7 |
| tropical | 16 | 692 | 96.6 / 42.0 | 98.0 / 78.2 | 99.9 / 44.1 | 99.7 / 80.2 |
| tropical | 32 | 2404 | 98.6 / 46.9 | 98.0 / 85.9 | 100.0 / 44.3 | 100.0 / 74.5 |

## Minimum tested width attaining the joint criterion

Criterion: all three seeds >=99% expected native and >=99% expected irregular-256 accuracy. This is an empirical minimum among tested widths, not a representational lower bound.

| Domain | Ordinary RL | Noise RL | CE | Noise CE |
|---|---|---|---|---|
| nand | not attained | 2 (22 params) | not attained | 2 (22 params) |
| minimax | not attained | 8 (203 params) | not attained | 4 (71 params) |
| sets | not attained | not attained | not attained | 4 (80 params) |
| rps | not attained | not attained | not attained | not attained |
| tropical | not attained | not attained | not attained | not attained |

## Richer payoff and set/relational operations (width32)

| Domain | Ordinary RL | Noise RL | CE | Noise CE |
|---|---:|---:|---:|---:|
| minmax8 | 96.4 / 24.5 | 99.5 / 47.8 | 97.4 / 30.4 | 99.9 / 58.6 |
| minmax16 | 68.9 / 17.9 | 69.4 / 26.0 | 77.1 / 19.0 | 77.2 / 33.7 |
| setext | 46.5 / 39.8 | 47.7 / 34.0 | 97.5 / 46.4 | 97.1 / 87.0 |
| setext16 | 14.5 / 12.3 | 13.9 / 12.6 | 10.7 / 9.3 | 10.5 / 8.9 |
| relation | 62.9 / 16.1 | 68.1 / 27.7 | 70.3 / 11.2 | 70.1 / 34.5 |

## Untied six-layer baseline (width16, last layer repeated beyond six ticks)

| Domain | Ordinary RL | Noise RL | CE | Noise CE |
|---|---:|---:|---:|---:|
| nand | 78.5 / 51.2 | 78.5 / 46.7 | 100.0 / 68.2 | 100.0 / 78.7 |
| minimax | 100.0 / 52.4 | 100.0 / 55.7 | 100.0 / 52.9 | 100.0 / 52.1 |
| rps | 86.7 / 31.5 | 86.7 / 31.4 | 100.0 / 31.0 | 100.0 / 31.2 |

## Noise-dose comparison (width16)

| Domain | RL | Noise .1 | Noise .3 |
|---|---:|---:|---:|
| nand | 100.0 / 76.2 | 100.0 / 86.5 | 100.0 / 100.0 |
| minimax | 99.7 / 49.5 | 100.0 / 78.2 | 100.0 / 97.9 |
| sets | 88.3 / 67.4 | 100.0 / 90.5 | 100.0 / 97.4 |
| rps | 100.0 / 71.9 | 100.0 / 90.6 | 100.0 / 98.0 |
| tropical | 96.6 / 42.0 | 96.8 / 43.7 | 98.0 / 78.2 |

## Frozen 22-parameter NAND circuits

| Circuit | Ordinary RL exact words | Noise RL | CE | Noise CE |
|---|---:|---:|---:|---:|
| add 256 | 4/12 | 12/12 | 4/12 | 12/12 |
| add 1024 | 2/12 | 12/12 | 0/12 | 12/12 |
| dag 100000 | 0/12 | 12/12 | 0/12 | 12/12 |
| mul 64 | 4/12 | 12/12 | 4/12 | 12/12 |
| sort 64 | 4/12 | 12/12 | 4/12 | 12/12 |

## Compute accounting

Estimated main recurrent matrix FLOPs = 2 H² × number of recurrent matrices × (forward node-ticks + 2 × backward node-ticks). Inference uses forward node-ticks. Omits input/readout projections, elementwise operations, sampling, and task generation. This proxy is not measured hardware FLOPs.

| NAND width | Parameters | Mean training node-ticks (F+B) | Estimated recurrent train FLOPs | Estimated held-out inference FLOPs |
|---|---:|---:|---:|---:|
| 2 | 22 | 50,691,072 | 1,216,585,728 | 18,788,448 |
| 4 | 58 | 50,691,072 | 4,866,342,912 | 75,153,792 |
| 8 | 178 | 50,691,072 | 19,465,371,648 | 300,615,168 |
| 16 | 610 | 50,691,072 | 77,861,486,592 | 1,202,460,672 |
| 32 | 2242 | 50,691,072 | 311,445,946,368 | 4,809,842,688 |

Noise benefits supervised learning as well as RL. No claim that noise is uniquely RL-specific. Untied comparison changes parameter count and requires a last-layer reuse heuristic; it is not a parameter-matched alternative recurrent architecture. New richer classes require training because the original readout is fixed. Set difference and complement are encoded as binary operator tags (complement ignores right operand); relations are independently verified as sets of ordered pairs.
