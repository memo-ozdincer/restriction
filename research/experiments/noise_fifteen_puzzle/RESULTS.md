# Fifteen-puzzle native action search

Four paired seeds, matched common and intervention work, all rewarded paths independently replayed. Exact fork, action budgets and bank hashes match.

**Qualification failed:** common ordinary shallow heldout success was only 4.6–5.0%, below the preregistered 70% threshold. Training success was approximately 30%, indicating task-distribution overfit rather than complete reward starvation. This is a negative acquisition/transfer pilot, not evidence against noise on an already competent 15-puzzle baseline.

| Bank | Recurrent ticks | Ordinary wins | Noise wins |
|---|---:|---:|---:|
| shallow-6 | 6 | 512/11520 | 512/11520 |
| shallow-12 | 12 | 513/11520 | 513/11520 |
| medium-6 | 6 | 0/6144 | 0/6144 |
| medium-12 | 12 | 0/6144 | 0/6144 |
| hard-6 | 6 | 0/6144 | 0/6144 |
| hard-12 | 12 | 0/6144 | 0/6144 |

## Classical comparator

The medium/hard bank was filtered for Manhattan-only IDA* difficulty, not stronger solvers. A disjoint additive pattern database (PDB) comparator solves most of the original hard roots. Every reported solved path independently replayed. A stress bank of 16 new roots failing 1M PDB expansions was frozen before model outcomes. This does not establish failure of all modern solvers.

| Bank | solved ≤10k PDB expansions | solved ≤100k | solved ≤1m |
|---|---:|---:|---:|
| medium | 24/24 | 24/24 | 24/24 |
| hard | 6/24 | 17/24 | 22/24 |
| stress | 0/16 | 0/16 | 0/16 |

| Baseline | Wins |
|---|---:|
| shallow-random | 80/2880 |
| shallow-manhattan | 2464/2880 |
| medium-random | 0/1536 |
| medium-manhattan | 8/1536 |
| hard-random | 0/1536 |
| hard-manhattan | 0/1536 |

## Frozen action/recurrence scaling

Every original checkpoint, identical new starts and action draws. First hitting times use one 320-action trajectory per replicate, no noise; reusing trajectory avoids independent sampling at each horizon. 16 trajectories per root per model.

| Bank | Internal ticks | Ordinary wins ≤16/32/64/80/160/320 | Noise wins ≤16/32/64/80/160/320 | Denominator per arm |
|---|---:|---|---|---:|
| shallow-3 | 3 | 128/128/130/132/132/139 | 128/128/130/132/132/137 | 2880 |
| medium-3 | 3 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1536 |
| hard-3 | 3 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1536 |
| stress-3 | 3 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1024 |
| shallow-6 | 6 | 128/128/130/132/132/139 | 128/128/129/131/131/136 | 2880 |
| medium-6 | 6 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1536 |
| hard-6 | 6 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1536 |
| stress-6 | 6 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1024 |
| shallow-12 | 12 | 128/128/130/132/132/139 | 128/128/129/131/131/136 | 2880 |
| medium-12 | 12 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1536 |
| hard-12 | 12 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1536 |
| stress-12 | 12 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1024 |
| shallow-24 | 24 | 128/128/130/132/132/139 | 128/128/129/131/131/136 | 2880 |
| medium-24 | 24 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1536 |
| hard-24 | 24 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1536 |
| stress-24 | 24 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1024 |

## Difficulty bins at 320 actions

| Bank | Distance or PDB bound | Ordinary, ticks 3/6/12/24 | Noise, ticks 3/6/12/24 |
|---|---|---|---|
| shallow | 1–1 | 64/64, 64/64, 64/64, 64/64 | 64/64, 64/64, 64/64, 64/64 |
| shallow | 2–2 | 64/64, 64/64, 64/64, 64/64 | 64/64, 64/64, 64/64, 64/64 |
| shallow | 3–3 | 4/192, 4/192, 4/192, 4/192 | 4/192, 3/192, 3/192, 3/192 |
| shallow | 4–4 | 7/512, 7/512, 7/512, 7/512 | 5/512, 5/512, 5/512, 5/512 |
| shallow | 5–5 | 0/512, 0/512, 0/512, 0/512 | 0/512, 0/512, 0/512, 0/512 |
| shallow | 6–6 | 0/512, 0/512, 0/512, 0/512 | 0/512, 0/512, 0/512, 0/512 |
| shallow | 7–7 | 0/512, 0/512, 0/512, 0/512 | 0/512, 0/512, 0/512, 0/512 |
| shallow | 8–8 | 0/512, 0/512, 0/512, 0/512 | 0/512, 0/512, 0/512, 0/512 |
| medium | 10–19 | 0/576, 0/576, 0/576, 0/576 | 0/576, 0/576, 0/576, 0/576 |
| medium | 20–29 | 0/896, 0/896, 0/896, 0/896 | 0/896, 0/896, 0/896, 0/896 |
| medium | 30–39 | 0/64, 0/64, 0/64, 0/64 | 0/64, 0/64, 0/64, 0/64 |
| hard | 20–29 | 0/704, 0/704, 0/704, 0/704 | 0/704, 0/704, 0/704, 0/704 |
| hard | 30–39 | 0/768, 0/768, 0/768, 0/768 | 0/768, 0/768, 0/768, 0/768 |
| hard | 40–49 | 0/64, 0/64, 0/64, 0/64 | 0/64, 0/64, 0/64, 0/64 |
| stress | 30–39 | 0/896, 0/896, 0/896, 0/896 | 0/896, 0/896, 0/896, 0/896 |
| stress | 40–49 | 0/128, 0/128, 0/128, 0/128 | 0/128, 0/128, 0/128, 0/128 |

## Common curriculum qualification

| Seed | Train d1/2 | Unseen d3/4 | Prefix train reward | Qualification |
|---:|---:|---:|---:|---|
| 42 | 319/384 | 1/704 | 50.60% | False |
| 43 | 319/384 | 122/704 | 48.22% | False |
| 44 | 320/384 | 1/704 | 50.51% | False |
| 45 | 320/384 | 1/704 | 51.09% | False |

No prefix passed the fixed qualification, so no treatment fork was run. No further training budget spent.

## Frozen transfer of native-competent 2×3 policies to larger grids

No retraining. Same learned local recurrence, same normalized position features and exact action checker. Original 2×3 shallow expected success ~99.9% for both arms. Every new board is fixed and action uniforms are paired. No direct source topology/size calibration was performed.

| Bank | Internal ticks | Ordinary wins ≤12/24/48/80/160/320 | Noise wins ≤12/24/48/80/160/320 | Denominator per arm |
|---|---:|---|---|---:|
| 3x3-3 | 3 | 516/805/1033/1186/1345/1492 | 751/1012/1176/1261/1364/1444 | 4096 |
| 4x4-shallow-3 | 3 | 603/882/1141/1315/1477/1577 | 949/1416/1723/1866/1971/2057 | 2880 |
| 4x4-medium-3 | 3 | 0/0/2/2/4/13 | 0/1/6/14/35/50 | 1536 |
| 4x4-hard-3 | 3 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1536 |
| 4x4-stress-3 | 3 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1024 |
| 3x3-6 | 6 | 488/702/895/1023/1132/1234 | 717/925/1065/1129/1210/1277 | 4096 |
| 4x4-shallow-6 | 6 | 551/757/928/1074/1227/1307 | 701/935/1187/1382/1592/1717 | 2880 |
| 4x4-medium-6 | 6 | 0/0/0/0/6/15 | 0/0/1/3/6/10 | 1536 |
| 4x4-hard-6 | 6 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1536 |
| 4x4-stress-6 | 6 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1024 |
| 3x3-12 | 12 | 287/371/460/521/606/694 | 438/553/674/740/817/883 | 4096 |
| 4x4-shallow-12 | 12 | 411/530/639/710/802/839 | 378/518/653/750/850/930 | 2880 |
| 4x4-medium-12 | 12 | 0/0/0/0/0/0 | 0/0/0/0/0/1 | 1536 |
| 4x4-hard-12 | 12 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1536 |
| 4x4-stress-12 | 12 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1024 |
| 3x3-24 | 24 | 215/276/339/383/445/522 | 291/416/537/617/719/810 | 4096 |
| 4x4-shallow-24 | 24 | 317/391/452/523/581/616 | 260/347/404/440/492/526 | 2880 |
| 4x4-medium-24 | 24 | 0/0/0/0/0/0 | 0/0/0/0/0/1 | 1536 |
| 4x4-hard-24 | 24 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1536 |
| 4x4-stress-24 | 24 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 1024 |

### Exact 3×3 depth bins, 320 native actions

| Distance | Internal ticks | Ordinary wins | Noise wins |
|---|---:|---:|---:|
| 1-6 | 3 | 850/1024 | 877/1024 |
| 1-6 | 6 | 761/1024 | 808/1024 |
| 1-6 | 12 | 496/1024 | 590/1024 |
| 1-6 | 24 | 398/1024 | 576/1024 |
| 7-12 | 3 | 443/1024 | 445/1024 |
| 7-12 | 6 | 365/1024 | 378/1024 |
| 7-12 | 12 | 172/1024 | 243/1024 |
| 7-12 | 24 | 103/1024 | 200/1024 |
| 13-20 | 3 | 144/1024 | 99/1024 |
| 13-20 | 6 | 84/1024 | 77/1024 |
| 13-20 | 12 | 19/1024 | 34/1024 |
| 13-20 | 24 | 10/1024 | 29/1024 |
| 21-31 | 3 | 55/1024 | 23/1024 |
| 21-31 | 6 | 24/1024 | 14/1024 |
| 21-31 | 12 | 7/1024 | 16/1024 |
| 21-31 | 24 | 11/1024 | 5/1024 |
