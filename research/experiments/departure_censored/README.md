# An easier target can retain access that an intermediate target suppresses

A search has built six compatible ten-bit words. It has 440 choices for the seventh word. After this one choice the same maximum-degree constructor runs to the end, breaking ties uniformly. For each move, we know its exact chance of reaching the 40-word optimum from an earlier enumeration. Those chances were used only for evaluation.

Give a selector a terminal bit for reaching a smaller goal. For example, at a goal of 33 it sees only whether the 33rd word was reached; the rest of the trajectory is hidden. It ranks moves by this binary success frequency, chooses uniformly from the highest-scoring decile (fractional inclusion at cutoff ties), and hands control back to the ordinary solver for a full attempt. Training here is empirical action ranking on one fixed prefix. This experiment changes the practice goal.

| Practice cutoff | Full-goal hit rate, move 7, discovery | Move 7, fresh practice rollouts | Move 11, fresh practice rollouts |
| --- | ---: | ---: | ---: |
| Uniform legal move | 7.02% | 7.02% | 0.448% |
| 33 words | 28.03% | 23.67% | 2.56% |
| 35 words | 1.78% | 0.42% | 3.45% |
| 36 words | 0% | 0% | 0% |
| 37 words | 47.47% | 47.47% | 4.56% |

36 was the prespecified primary cutoff: the ordinary constructor already attained this score. The 33/37 comparison was discovered in a sweep of cutoffs 31–40, then repeated on fresh independent continuations, including a second prefix at a different decision. Absolute success rates are exact conditional on the action rankings constructed from finite rollout panels. Top deciles contain 44 and 29 actions respectively before ties. The action sequences at the two decisions are native greedy prefixes up to cube symmetries. They belong to the same benchmark; this is not cross-instance transfer.

One example explains why cutoff matters. At decision seven, word 828 retains sixteen mathematical completions. In 256 fresh runs it produced 229 codes of size 36 and 27 of size 32; its exact probability of 40 under ordinary continuation is zero. Word 795 retains ten mathematical completions. In the same sized panel it finished at 32 three times, 33 seventy-six times, 34 twenty-five times, 35 ten times, 37 twice and 40 one hundred forty times. Its exact probability of 40 is 5/9. Practice ending at 33 favors 795. At 36 the ranking reverses. At 37 the shortcut that reliably scores 36 no longer earns any reward. The counts for other moves and cutoffs are saved with the results.

At the seventh decision 7,946 of 8,214 fresh finishes of size at least 37 went all the way to 40. At the eleventh decision it was 305 of 621. The 37-cutoff result therefore benefits from how often the two outcomes coincide. The cutoff-33 selection uses no information after word 33. Other cutoffs do not yield a monotone trend. No global rule for selecting practice goals or learned end-to-end compute advantage has been established. The earlier symmetry-aware solver recovers an optimum in milliseconds.

The original discovery scores use all 440×32 saved releases. The confirmation uses 440×256 and 295×256 fresh greedy continuations with independent deterministic RNG streams per move. Every new run’s endpoint is stored in panel7.txt.gz or panel11.txt.gz. Each table row starts with the move ID followed by 256 endpoints in seed order. examples7.txt and examples11.txt save one complete path per observed endpoint size with its seed index first. verify.py independently checks those examples for pairwise compatibility. Original full trajectories, precomputed exact probabilities and their derivations are in [the code-trade study](../code_trade_probe/README.md). [Registration](PLAN.md) · [Discovery rankings](scores.json) · [Fresh rankings](fresh.json)

Base 8bc2eed2, dirty worktree with concurrent research. Local Apple CPU, clang++ C++17, Python standard library, no model checkpoint. Run python3 test.py and python3 verify.py here to reproduce both tables from the archived inputs. To regenerate the fresh endpoints compile panel.cpp with clang++ -std=c++17 -O3 -mcpu=native. Pass the six arguments 3 12 48 192 768 86 for decision seven or the ten arguments 788 958 756 420 945 903 869 685 972 808 for decision eleven. Stdout contains endpoint rows and stderr contains example witnesses.

## What live terminal-reward RL learned

A high-scoring slice and a trained stochastic policy can behave differently. At uniform action probabilities, the estimated tabular policy gradient for reaching 36 has a **positive** inner product with the exact gradient for reaching 40. This held at both decisions. With one free softmax logit per action, the inner product is the covariance of the two action success probabilities divided by the action count. This is a first-order statement at a particular policy. [Gradient estimates and Monte Carlo errors](gradient.json)

We then trained an actual tabular REINFORCE policy at decision seven. Every episode began at the same six-word prefix. The model chose a word; a real uniformly tie-broken greedy search continued until reaching the practice goal or exhausting legal words. The trainer received one terminal bit. It had no access to the exact move values, precomputed ranking or post-cutoff outcomes. All other choices remained ordinary, and the 40-word target was explicitly supplied only in its own training arm. At each recorded checkpoint the auditor evaluated the policy distribution against exact frozen-continuation probabilities. The initial full-goal probability was 7.0202% in all conditions.

| Reward at | Final full-goal success, four seeds (%) | Final training success in the last 1,024 episodes (%) |
| --- | --- | --- |
| 33 words | 0.00649, 0.00270, 0.00160, 27.7752 | 98.8, 99.2, 100.0, 99.9 |
| 36 words | 0.00192, 0.00143, 0.00113, 0.00107 | 75.4, 75.9, 76.8, 73.0 |
| 40 words | 55.5487, 55.5498, 55.5491, 55.5514 | 53.2, 55.0, 54.3, 56.2 |

All four 36-word policies rose above the uniform baseline at an early registered checkpoint, reaching individual checkpoint highs between 7.50% and 8.03%, before losing almost all access to 40. Each of the four direct 40-word policies learned a different modal move, all with the same exact strict-goal probability of 5/9. Selection at cutoff 33 improved the mixed top-decile policy, but three of four live learners concentrated on a move with zero strict-goal value. This distinction limits both a simple curriculum claim and any inference from the early gradient sign. The experiment grants a privileged prefix and departure time identified in earlier work. Its cost is 786,432 training continuations total, plus the separately disclosed prior audits, simulations and exact post-training evaluation.

Compile train.cpp with clang++ -std=c++17 -O3 -mcpu=native; run the executable with goal 33, 36 or 40 and seed 0 through 3. Each run writes 65,536 packed actions and rewards (little-endian uint16, 2 times chosen word plus binary reward), plus probability snapshots. Run python3 training_audit.py to compress these and independently replay every policy update and all 120 recorded distributions, using NumPy. [All curves](training.json) · [Registration and optimizer](PLAN.md)
