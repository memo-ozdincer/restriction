# Returning to the real reward after proxy specialization

All policies faced the same 440 legal seventh moves, the same ordinary greedy continuation, and the same new binary reward for reaching 40. The only arm difference was the initial action distribution. We restored the four saved final policies per cutoff from their probabilities, which determine their logits up to a common constant. Every arm started with a zero EMA baseline. Each received 65,536 additional on-policy episodes. Across 16 continuations the trainer chose 1,048,576 actions and obtained all binary rewards through live circuit-free binary-code construction. An independent audit reproduced the initial probabilities, verified that every logged successful choice admits an optimum, and combined the saved policies with the earlier exact greedy completion probabilities.

| Initialization | Strict reward wins per seed in order | Exact final probability of 40 per seed |
|---|---|---|
| Uniform reset | 35,227 / 35,010 / 35,283 / 34,964 | 55.55%, 55.55%, 55.55%, 55.55% |
| After 33-word practice | 18,800 / 4 / 2 / 18,058 | 55.54%, 0.00746%, 0.00264%, 27.78% |
| After 36-word practice | 0 / 2 / 2 / 3 | 0.00192%, 0.00239%, 0.00188%, 0.00230% |
| After 40-word practice | 36,373 / 36,281 / 36,526 / 36,673 | 55.55%, 55.55%, 55.55%, 55.55% |

The four 36-word policies collectively sampled an action capable of strict success on only 16 of 262,144 opportunities. One received no strict reward. The other three received first rewards at episodes 50,806, 15,971 and 17,276. The uniform restarts received their first rewards within 44 episodes. Proxy and strict warm starts used 131,072 episodes end to end, counting prior practice. A fresh strict policy used 65,536. Retaining the first strict-policy training phase gives a matched 131,072-episode positive control.

The first 33-word policy demonstrates recovery can be delayed and substantial. It started with only 0.00649% strict access. Its first reward arrived on episode 1,962. Exact strict access was still 0.026% at 16,384 episodes, then reached 55.35% by 32,768 and 55.54% at the end. All figures concern one previously selected prefix, four initializations per objective and one budget. Policies have full mathematical support. The results establish a bounded training delay and show that attainable end performance after concentration depends on the initial policy and the subsequent stochastic trajectory.

Reproduce on a local Apple CPU with Python 3, NumPy and clang++ by running run.py and analyze.py here. The runner changes only the initial logits, continued reward target and random streams of the [registered live trainer](../departure_censored/train.cpp). Same release policy, update, learning rate and native checker. The raw dat archives contain one little-endian unsigned 16-bit word per episode, packed as twice the action ID plus the actual reward. The txt archives contain complete action probabilities at the registered checkpoints. [Registration](PLAN.md) · [All results](results.json)
