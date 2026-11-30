# Fresh-seed NAND reliability

Prespecified final-update selection, 20 fresh paired initializations per width and objective. Every model tested on identical frozen banks, exhaustive 65,536 multiplications included. Counts are independently trained models, not pooled circuit examples. Wilson intervals are descriptive 95% binomial intervals over fresh seeds; the fixed test battery is not a proof of universal correctness. All source policy hashes, equal budgets, within-objective fork hashes, and evaluation bank hashes verified.

| Parameters | Objective | Native ≥99% | Exhaustive multiply pass | Paired adders pass | All-gate DAG pass | Entire battery pass | 95% Wilson interval |
|---:|---|---:|---:|---:|---:|---:|---|
| 22 | ce | 13/20 | 3/20 | 2/20 | 2/20 | 2/20 | 2.8–30.1% |
| 22 | ce_noise | 12/20 | 12/20 | 12/20 | 12/20 | 12/20 | 38.7–78.1% |
| 22 | fixed | 14/20 | 3/20 | 2/20 | 2/20 | 2/20 | 2.8–30.1% |
| 22 | noise30 | 14/20 | 14/20 | 14/20 | 14/20 | 14/20 | 48.1–85.5% |
| 58 | ce | 15/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0.0–16.1% |
| 58 | ce_noise | 15/20 | 15/20 | 15/20 | 15/20 | 15/20 | 53.1–88.8% |
| 58 | fixed | 14/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0.0–16.1% |
| 58 | noise30 | 15/20 | 15/20 | 15/20 | 15/20 | 15/20 | 53.1–88.8% |

## Paired gains, native competence, and extended timing subset

| Params | Pair | Gain / loss / both pass | Native-pass models that pass entire battery | Extended timing-battery pass (ordinary → noise) |
|---:|---|---|---|---|
| 22 | fixed → noise30 | 12 / 0 / 2 | 2/14 → 14/14 | 6/20 → 14/20 |
| 22 | ce → ce_noise | 10 / 0 / 2 | 2/13 → 12/12 | 7/20 → 12/20 |
| 58 | fixed → noise30 | 15 / 0 / 0 | 0/14 → 15/15 | 5/20 → 15/20 |
| 58 | ce → ce_noise | 15 / 0 / 0 | 0/15 → 15/15 | 6/20 → 15/20 |

The extended timing battery includes the predetermined 32-pair multiplier subset, not all 65,536 pairs; it is not an extended exhaustive pass. Native competence is a post-training diagnostic, not a filter on primary seed counts.

## Exact multiplication scores (every seed)

| Params | Objective | Seed | Correct / 65536 | Entire battery |
|---:|---|---:|---:|---|
| 22 | ce | 100 | 0 | False |
| 22 | ce | 101 | 65536 | False |
| 22 | ce | 102 | 65536 | True |
| 22 | ce | 103 | 0 | False |
| 22 | ce | 104 | 0 | False |
| 22 | ce | 105 | 0 | False |
| 22 | ce | 106 | 65047 | False |
| 22 | ce | 107 | 2 | False |
| 22 | ce | 108 | 0 | False |
| 22 | ce | 109 | 65536 | True |
| 22 | ce | 110 | 7 | False |
| 22 | ce | 111 | 64936 | False |
| 22 | ce | 112 | 63065 | False |
| 22 | ce | 113 | 0 | False |
| 22 | ce | 114 | 526 | False |
| 22 | ce | 115 | 6740 | False |
| 22 | ce | 116 | 8915 | False |
| 22 | ce | 117 | 0 | False |
| 22 | ce | 118 | 53286 | False |
| 22 | ce | 119 | 0 | False |
| 22 | ce_noise | 100 | 0 | False |
| 22 | ce_noise | 101 | 65536 | True |
| 22 | ce_noise | 102 | 65536 | True |
| 22 | ce_noise | 103 | 0 | False |
| 22 | ce_noise | 104 | 0 | False |
| 22 | ce_noise | 105 | 0 | False |
| 22 | ce_noise | 106 | 65536 | True |
| 22 | ce_noise | 107 | 65536 | True |
| 22 | ce_noise | 108 | 3 | False |
| 22 | ce_noise | 109 | 65536 | True |
| 22 | ce_noise | 110 | 65536 | True |
| 22 | ce_noise | 111 | 65536 | True |
| 22 | ce_noise | 112 | 65536 | True |
| 22 | ce_noise | 113 | 0 | False |
| 22 | ce_noise | 114 | 65536 | True |
| 22 | ce_noise | 115 | 65536 | True |
| 22 | ce_noise | 116 | 65536 | True |
| 22 | ce_noise | 117 | 0 | False |
| 22 | ce_noise | 118 | 65536 | True |
| 22 | ce_noise | 119 | 0 | False |
| 22 | fixed | 100 | 0 | False |
| 22 | fixed | 101 | 65536 | False |
| 22 | fixed | 102 | 65536 | True |
| 22 | fixed | 103 | 815 | False |
| 22 | fixed | 104 | 0 | False |
| 22 | fixed | 105 | 0 | False |
| 22 | fixed | 106 | 62770 | False |
| 22 | fixed | 107 | 0 | False |
| 22 | fixed | 108 | 3201 | False |
| 22 | fixed | 109 | 65536 | True |
| 22 | fixed | 110 | 2 | False |
| 22 | fixed | 111 | 35939 | False |
| 22 | fixed | 112 | 54699 | False |
| 22 | fixed | 113 | 0 | False |
| 22 | fixed | 114 | 3 | False |
| 22 | fixed | 115 | 534 | False |
| 22 | fixed | 116 | 50 | False |
| 22 | fixed | 117 | 0 | False |
| 22 | fixed | 118 | 47513 | False |
| 22 | fixed | 119 | 0 | False |
| 22 | noise30 | 100 | 0 | False |
| 22 | noise30 | 101 | 65536 | True |
| 22 | noise30 | 102 | 65536 | True |
| 22 | noise30 | 103 | 65536 | True |
| 22 | noise30 | 104 | 0 | False |
| 22 | noise30 | 105 | 0 | False |
| 22 | noise30 | 106 | 65536 | True |
| 22 | noise30 | 107 | 65536 | True |
| 22 | noise30 | 108 | 65536 | True |
| 22 | noise30 | 109 | 65536 | True |
| 22 | noise30 | 110 | 65536 | True |
| 22 | noise30 | 111 | 65536 | True |
| 22 | noise30 | 112 | 65536 | True |
| 22 | noise30 | 113 | 0 | False |
| 22 | noise30 | 114 | 65536 | True |
| 22 | noise30 | 115 | 65536 | True |
| 22 | noise30 | 116 | 65536 | True |
| 22 | noise30 | 117 | 0 | False |
| 22 | noise30 | 118 | 65536 | True |
| 22 | noise30 | 119 | 0 | False |
| 58 | ce | 100 | 1 | False |
| 58 | ce | 101 | 0 | False |
| 58 | ce | 102 | 53611 | False |
| 58 | ce | 103 | 1 | False |
| 58 | ce | 104 | 534 | False |
| 58 | ce | 105 | 0 | False |
| 58 | ce | 106 | 3 | False |
| 58 | ce | 107 | 63383 | False |
| 58 | ce | 108 | 1 | False |
| 58 | ce | 109 | 28 | False |
| 58 | ce | 110 | 8738 | False |
| 58 | ce | 111 | 0 | False |
| 58 | ce | 112 | 65294 | False |
| 58 | ce | 113 | 534 | False |
| 58 | ce | 114 | 26873 | False |
| 58 | ce | 115 | 53705 | False |
| 58 | ce | 116 | 65470 | False |
| 58 | ce | 117 | 0 | False |
| 58 | ce | 118 | 6892 | False |
| 58 | ce | 119 | 0 | False |
| 58 | ce_noise | 100 | 65536 | True |
| 58 | ce_noise | 101 | 0 | False |
| 58 | ce_noise | 102 | 65536 | True |
| 58 | ce_noise | 103 | 65536 | True |
| 58 | ce_noise | 104 | 65536 | True |
| 58 | ce_noise | 105 | 0 | False |
| 58 | ce_noise | 106 | 65536 | True |
| 58 | ce_noise | 107 | 65536 | True |
| 58 | ce_noise | 108 | 65536 | True |
| 58 | ce_noise | 109 | 65536 | True |
| 58 | ce_noise | 110 | 65536 | True |
| 58 | ce_noise | 111 | 2 | False |
| 58 | ce_noise | 112 | 65536 | True |
| 58 | ce_noise | 113 | 65536 | True |
| 58 | ce_noise | 114 | 65536 | True |
| 58 | ce_noise | 115 | 65536 | True |
| 58 | ce_noise | 116 | 65536 | True |
| 58 | ce_noise | 117 | 0 | False |
| 58 | ce_noise | 118 | 65536 | True |
| 58 | ce_noise | 119 | 0 | False |
| 58 | fixed | 100 | 1 | False |
| 58 | fixed | 101 | 1 | False |
| 58 | fixed | 102 | 47385 | False |
| 58 | fixed | 103 | 0 | False |
| 58 | fixed | 104 | 2 | False |
| 58 | fixed | 105 | 0 | False |
| 58 | fixed | 106 | 0 | False |
| 58 | fixed | 107 | 57131 | False |
| 58 | fixed | 108 | 1 | False |
| 58 | fixed | 109 | 0 | False |
| 58 | fixed | 110 | 161 | False |
| 58 | fixed | 111 | 0 | False |
| 58 | fixed | 112 | 63180 | False |
| 58 | fixed | 113 | 534 | False |
| 58 | fixed | 114 | 3 | False |
| 58 | fixed | 115 | 1234 | False |
| 58 | fixed | 116 | 65059 | False |
| 58 | fixed | 117 | 0 | False |
| 58 | fixed | 118 | 43804 | False |
| 58 | fixed | 119 | 0 | False |
| 58 | noise30 | 100 | 65536 | True |
| 58 | noise30 | 101 | 65536 | True |
| 58 | noise30 | 102 | 65536 | True |
| 58 | noise30 | 103 | 65536 | True |
| 58 | noise30 | 104 | 65536 | True |
| 58 | noise30 | 105 | 0 | False |
| 58 | noise30 | 106 | 65536 | True |
| 58 | noise30 | 107 | 65536 | True |
| 58 | noise30 | 108 | 65536 | True |
| 58 | noise30 | 109 | 0 | False |
| 58 | noise30 | 110 | 65536 | True |
| 58 | noise30 | 111 | 0 | False |
| 58 | noise30 | 112 | 65536 | True |
| 58 | noise30 | 113 | 65536 | True |
| 58 | noise30 | 114 | 65536 | True |
| 58 | noise30 | 115 | 65536 | True |
| 58 | noise30 | 116 | 65536 | True |
| 58 | noise30 | 117 | 0 | False |
| 58 | noise30 | 118 | 65536 | True |
| 58 | noise30 | 119 | 0 | False |

## Timing and failure recovery

Registered = 2(D+1). Extended = 4(D+1). First persistent correctness means first tick after the last observed failure in the finite window, not guaranteed forever. Relapses count correct→incorrect transitions. Exhaustive scoring only at registered horizon; timing on predeclared multiplier subset and all other cases.

| Params | Objective | Bank | Depth | Registered all-case models | Extended all-case models | Median first persistent tick (settled cases) | Median tick/(D+1) | Relapses | Final wrong gates / total |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 22 | ce | mul_timing | 70 | 5/20 | 9/20 | 90.5 | 1.275 | 65 | 147319/835840 |
| 22 | ce | add_prefix | 28 | 3/20 | 7/20 | 60.0 | 2.069 | 9 | 685591/3695360 |
| 22 | ce | add_ripple | 259 | 2/20 | 7/20 | 121.0 | 0.465 | 0 | 225372/1228800 |
| 22 | ce | dag10 | 10 | 2/20 | 7/20 | 26.0 | 2.364 | 0 | 1307017/8000000 |
| 22 | ce | dag100 | 100 | 8/20 | 9/20 | 101.0 | 1.000 | 0 | 1655000/8000000 |
| 22 | ce_noise | mul_timing | 70 | 12/20 | 12/20 | 41.0 | 0.577 | 184 | 126538/835840 |
| 22 | ce_noise | add_prefix | 28 | 12/20 | 12/20 | 29.0 | 1.000 | 39 | 609943/3695360 |
| 22 | ce_noise | add_ripple | 259 | 12/20 | 12/20 | 39.0 | 0.150 | 1750 | 179867/1228800 |
| 22 | ce_noise | dag10 | 10 | 12/20 | 12/20 | 14.0 | 1.273 | 0 | 1295456/8000000 |
| 22 | ce_noise | dag100 | 100 | 12/20 | 12/20 | 100.0 | 0.990 | 0 | 1562994/8000000 |
| 22 | fixed | mul_timing | 70 | 3/20 | 7/20 | 97.0 | 1.366 | 73 | 131232/835840 |
| 22 | fixed | add_prefix | 28 | 3/20 | 7/20 | 66.5 | 2.293 | 6 | 601987/3695360 |
| 22 | fixed | add_ripple | 259 | 3/20 | 8/20 | 103.0 | 0.396 | 0 | 220009/1228800 |
| 22 | fixed | dag10 | 10 | 2/20 | 6/20 | 24.0 | 2.182 | 1 | 1103218/8000000 |
| 22 | fixed | dag100 | 100 | 7/20 | 8/20 | 101.0 | 1.000 | 0 | 1200959/8000000 |
| 22 | noise30 | mul_timing | 70 | 14/20 | 14/20 | 45.0 | 0.634 | 173 | 94807/835840 |
| 22 | noise30 | add_prefix | 28 | 14/20 | 14/20 | 30.0 | 1.034 | 68 | 457150/3695360 |
| 22 | noise30 | add_ripple | 259 | 14/20 | 14/20 | 32.0 | 0.123 | 314 | 135775/1228800 |
| 22 | noise30 | dag10 | 10 | 14/20 | 14/20 | 15.0 | 1.364 | 0 | 962495/8000000 |
| 22 | noise30 | dag100 | 100 | 14/20 | 14/20 | 100.0 | 0.990 | 0 | 1170158/8000000 |
| 58 | ce | mul_timing | 70 | 2/20 | 8/20 | 118.5 | 1.669 | 42 | 127679/835840 |
| 58 | ce | add_prefix | 28 | 0/20 | 6/20 | 75.0 | 2.586 | 3 | 550162/3695360 |
| 58 | ce | add_ripple | 259 | 0/20 | 6/20 | 131.0 | 0.504 | 0 | 217232/1228800 |
| 58 | ce | dag10 | 10 | 0/20 | 6/20 | 34.0 | 3.091 | 0 | 1017764/8000000 |
| 58 | ce | dag100 | 100 | 6/20 | 8/20 | 101.0 | 1.000 | 0 | 1349219/8000000 |
| 58 | ce_noise | mul_timing | 70 | 15/20 | 15/20 | 40.0 | 0.563 | 138 | 69747/835840 |
| 58 | ce_noise | add_prefix | 28 | 15/20 | 15/20 | 27.5 | 0.948 | 87 | 346347/3695360 |
| 58 | ce_noise | add_ripple | 259 | 15/20 | 15/20 | 27.0 | 0.104 | 1800 | 110800/1228800 |
| 58 | ce_noise | dag10 | 10 | 15/20 | 15/20 | 13.5 | 1.227 | 0 | 649769/8000000 |
| 58 | ce_noise | dag100 | 100 | 15/20 | 15/20 | 100.0 | 0.990 | 0 | 863544/8000000 |
| 58 | fixed | mul_timing | 70 | 1/20 | 5/20 | 113.0 | 1.592 | 21 | 151209/835840 |
| 58 | fixed | add_prefix | 28 | 0/20 | 5/20 | 76.0 | 2.621 | 2 | 640378/3695360 |
| 58 | fixed | add_ripple | 259 | 0/20 | 5/20 | 138.0 | 0.531 | 0 | 246735/1228800 |
| 58 | fixed | dag10 | 10 | 1/20 | 6/20 | 33.0 | 3.000 | 0 | 1057945/8000000 |
| 58 | fixed | dag100 | 100 | 4/20 | 6/20 | 101.0 | 1.000 | 0 | 1785107/8000000 |
| 58 | noise30 | mul_timing | 70 | 15/20 | 15/20 | 42.0 | 0.592 | 111 | 79435/835840 |
| 58 | noise30 | add_prefix | 28 | 15/20 | 15/20 | 28.0 | 0.966 | 92 | 380625/3695360 |
| 58 | noise30 | add_ripple | 259 | 15/20 | 15/20 | 31.0 | 0.119 | 3322 | 112690/1228800 |
| 58 | noise30 | dag10 | 10 | 15/20 | 15/20 | 14.0 | 1.273 | 0 | 804900/8000000 |
| 58 | noise30 | dag100 | 100 | 15/20 | 15/20 | 100.0 | 0.990 | 0 | 975420/8000000 |

All exhaustive rates, per-case timing records, gate errors, and paired task hashes are present in raw JSON. Argmax of the two logits is used for greedy classification, with tie assigned class zero. No sampling of outputs is required.
