## Additional solver audit (registered before training results)
The Manhattan-only 10k-expansion filter is a limited-budget baseline, not
a statement about current strong puzzle solvers. Audit the same frozen
hard/medium banks using exact IDA* with additive disjoint pattern databases
(tiles {1,2,3,4}, {5,6,7,8}, {9,10,11,12}, {13,14,15}). Each database
stores abstract shortest cost charging one only on moves of its assigned
tiles and zero otherwise, including blank position. Sum is admissible
since each move charges exactly one group. No trained policy or sampled
outcome informs this comparator. Report preprocessing separate and solve
counts at 10k,100k,1m expanded nodes per instance. Model training/eval
unchanged. This is a classical solver strength audit, not equivalent
compute accounting or claim of surpassing state-of-the-art.
