# Direct terminal-only circuit learning versus primitive pretraining

Motivating result: frozen tiny-NAND noise policies evaluate 64-bit multiply
and sorting circuits at nearly perfect greedy accuracy without target-task
training. Is learning directly on a much larger whole-output task easy?
Compare the exact original initial weights against direct RL on 4-bit
carry-save multiplication and 16-bit population count. Same architecture,
sixteen channels; full circuit observation, exact all-output correctness
reward, eight rollout group, four tasks/update. No intermediate labels.
Direct execution receives at least the original tiny-tree training's full
counted (forward + backward, including calibration) node-tick budget,
then five times that budget. Evaluate direct checkpoints and frozen
ordinary/noise policies on identical noise-free fresh banks. This tests
direct learning of execution, not inventing an arithmetic circuit. Direct
task is easier than the previous 64-bit tests because a direct gradient
might otherwise be too rare to observe. Report mixed groups and counts.
