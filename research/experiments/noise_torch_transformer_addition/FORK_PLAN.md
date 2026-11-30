# Terminal-RL continuation from native-competent attention checkpoints

Motivating result: all eight ordinary CE attention checkpoints mastered
native width5, while all from-scratch RL arms failed native acquisition.
The CE checkpoints still extrapolated poorly (global 0% random32; local
27%). To distinguish reward-starvation acquisition from compositional
learning, fork each final ordinary CE checkpoint into 1200 ordinary or
noisy (.3) terminal-RL updates on the exact original small-width tasks.
Both branches reset Adam identically because original CE optimizer state
was not archived, and use matched new task/action/noise RNG streams.
No intermediate or terminal target labels used in the RL loss beyond
binary exact-word reward. Frozen original CE checkpoint is reference.
Prespecified all 8 checkpoints, no selection by OOD. Evaluate full
original bank and report every seed. This is a new objective from a
supervised terminal-label initialization; not pure RL from scratch.
