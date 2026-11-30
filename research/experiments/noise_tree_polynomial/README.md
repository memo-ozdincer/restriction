# Hidden noise for autonomous tree-polynomial counterexample discovery

Registered question before launch: does internal Gaussian noise help a
recurrent generator discover exact counterexamples where earlier ordinary
autonomous generators returned zero? Existing raw-score CEM plus local
search found target violations n26/i13, n56/i28, but all fresh generator
samples failed. Harder n56/i27 and double violations remained entirely
unsolved even with search. Therefore start with n26/i13 and n56/i28,
not the known zero-signal hardest tasks. No analytical witness,
successful past code, local-search proposal, solver distance, or
intermediate reward enters the policy.

Native state: labeled tree via Prüfer sequence (length n-2). Exact integer
independence polynomial and target log-concavity defect use unchanged
existing verifier. A 16-channel recurrent categorical policy emits code
tokens autoregressively. Inputs are previous token, occurrence counts
(normalized by sequence length), normalized position; ordinary vs noisy
branches differ only by independent Gaussian .3 after each of two tanh
ticks per action. This is a new recurrent baseline, not a reproduction
of the old tabular autoregressor. Both modes from identical initialization,
512 ordinary prefix updates and 512 treatment updates. Terminal reward
uses the existing raw signed defect, normalized defect, or exact binary
target success, with separate arms; no shaping by intermediate state.
Terminal groups of 128 proposals, group-standardized REINFORCE. Exact
constant rewards give zero updates. Adam .003; gradient norm cap1.
No entropy reward, no local repair, no selection on test results.
Four paired seeds, two sizes, raw/normalized arms; binary starvation
control at n26 only (40 total runs). Same 131072 verifier calls per run,
separate fixed evaluation RNG, 4096 frozen independent proposals plus
one greedy code. Primary endpoint exact target success counts, unique
unlabeled witnesses and fresh unassisted success rate; secondary terminal
margin, structural diversity, nonzero/mixed groups and counts of
successful proposals before/after treatment. Report all runs even if zero,
and do not scale a starved objective solely for significance.
