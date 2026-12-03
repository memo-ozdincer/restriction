# How deep were the successful counterfactuals?

Of the 70 native changed pairs, 52 require following one copy edge, 16 require two, and two require three. The ordinary terminal-RL checkpoint solved **52/52, 16/16 and 1/2** respectively. The frozen base got **7/52, 0/16 and 0/2**. An interpreter limited to following one copy before reverting to the initial literal solved all 52 shallow pairs and zero of the other 18. Resolving referenced registers at their final values instead of their values at assignment time solved only 8/70.

These results show the trained gain includes handling two time-ordered copy dependencies on this generator. It would be premature to describe six-line programs as six levels of computational depth; only two queries test a three-edge live dependency. Queries on the same source are correlated. All traces and control predictions are in [results.json](results.json).
