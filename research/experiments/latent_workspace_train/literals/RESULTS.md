# The longer-trained workspace transmits the final written literal

We changed each initial and subsequently assigned literal in turn, incrementing it cyclically among 1–7, while keeping all other source tokens and questions fixed. The verifier checked each program version and identified the questions on which the answer actually changed. A paired success requires the full-vocabulary greedy model to emit the correct answers in both worlds. This targeted panel was registered after the original test; its 156 changed pairs reuse the same 26 structures and include related direct and +1 questions.

| Effective edit | Pairs | Frozen sealed | 192 sealed | 384 sealed | Ordinary 192 with source | Last literal plus requested increment |
|---|---:|---:|---:|---:|---:|---:|
| Initial register assignment | 98 | 0 | 3 | **4** | 96 | 6 |
| Later assignment that is the last literal written | 48 | 0 | 4 | **48** | 44 | 48 |
| Later assignment with another literal written afterwards | 10 | 0 | 1 | **0** | 10 | 0 |

The blinded 384-step adapter solved zero of the 156 changed pairs. In 802 individual answers where the correct output differed from the final textual literal plus the question increment, the 384-step sealed model gave that shortcut answer **701 times** and the correct answer 56 times. The ordinary model gave the shortcut answer 17 times and the correct answer 785 times. These are individual renderings in a one-edit audit, not 802 independent programs.

**Replayed failure.** After the initial registers, execute `x = y; z = 2; y = 7`. Change only the 2 to 3 and query `print(z)`. The sealed model says 7 for both programs. Ordinary RL says 2 and 3. A complementary example: in family 21, changing a late assignment `y = 4` to 5 propagates through `z = y; y = x; y = z`. Sealed RL returns 4 and 5 correctly, while ordinary RL returns 1 and 1. Since the changed literal is the last numeral written in that program, the simple last-literal rule also gets it right. Isolating the two classes of edits prevents an attractive trajectory from becoming an unwarranted algorithm claim.

**Decision.** Outcome-only training did create a source-dependent memory through the six slots. What it reliably carried at this budget was the latest written literal. Evidence for program-specific register execution under the seal remains weak. We do not infer that a particular hidden slot encodes a digit or that the model literally implements the shortcut. [Registered test](PLAN.md) · [All edited pairs and scores](raw.json) · [Summary](summary.json) · [Cluster accounting](accounting.txt)
