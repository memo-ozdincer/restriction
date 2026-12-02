# Frozen external-chunk reuse control, preregistered after partial results
Live qualified CE→RL endpoints (3 seeds) preserve short native competence
with noise, but direct 16-command execution remains about chance. Before
retrieving final endpoints, propose a diagnostic: use the identical frozen
model repeatedly on short chunks, feeding its own *predicted* symbol into
the next chunk, not the verifier's answer. This explicitly supplies serial
execution order at inference and therefore is **not** a native success,
new training method, or evidence of self-directed reasoning.

Hypothesis: ordinary and noisy policies' direct long-word failure reflects
inability to route and preserve internally reusable state across the prompt,
not absence of the primitive operation. Chunked calls may solve the same
long words almost exactly. If both direct and chunked fail, retention or
local composition errors still suffice to explain failure. If direct works,
the hypothesis is unnecessary.

Evaluate every qualified prefix and suffix (all arms, no selection), natural
16- and 32-command banks already used in the primary evaluation. Read out
the greedy argmax after six ticks for each chunk of length1,2,4; use it
as next start symbol. Count exact terminal answer, all intermediate chunk
outputs correct (checker only), and recurrent node- and pair-ticks per
word. Independent NumPy replay only; no additional train/eval compute on
cluster or learned weights. Note one-command wrapper can trivially achieve
perfect accuracy whenever all six transitions were already verified
correct, so width4 wrapper is more meaningful (local mixed composition).
