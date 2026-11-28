# Generic arithmetic programs for mathematical construction families

## Registered hypothesis (before execution)

A learner rewarded for one bounded executable program satisfying exact
combinatorial constraints at multiple sizes may discover a reusable
mathematical family, rather than specialize to a single finite object.
A smaller easier exact environment is needed to distinguish this from
the severe reward starvation in the tree-polynomial problem. Here the
program outputs two orthogonal diagonal Latin squares at any supplied n.
Each square has every symbol 0..n-1 exactly once in every row, column,
and both main diagonals; each ordered pair of corresponding entries
across the two squares occurs exactly once. Verifier does not prefer
any construction style. Feasible sizes are certified independently
by explicit arithmetic witness in the unit test, never sampled or
provided to the learner.

The program consists of two independent three-instruction arithmetic
register expressions, evaluated per cell with native input (row,column,n)
and generic constants 0..5. Operations add/subtract/multiply, floor
division, remainder, min/max, absolute difference, all bounded. Outputs
are reduced to the native symbol range with modulo n. No graph/Latin
square motifs or known witness formulas are in the policy; no
intermediate reward, search repair, or witness initialization. The
generic arithmetic DSL is nevertheless a strong representational prior.
This is elite-imitation CEM, not a policy-gradient claim.

Compare three arms at exactly 96,000 task verifier calls each (3 seeds):
random programs tested on n=5,7,11; CEM trained on n=5 only; CEM trained on
n=5,7,11. In single-size arm run 3x as many proposals per update at same
call count (training candidates per generation 768 vs 256), so single
arm gets more independent programs. Terminal score is number of exact
verified tasks out of the assigned set; ties randomized. Freeze the
program(s) at end, evaluate disjoint unseen n=13,17,19,25,35; no selection
using held-out outcomes. Also score 20,000 frozen policy samples on
n=5,7,11 and the held-out bank (count separately). Distinguish best
discovered fixed program (chosen by training score, tie broken by first
discovery) from learned policy reliability and all-training-success
program transfer. Hypothesis fails if family search gives no exact
solutions or no stronger held-out transfer than single-size/random
programs. Pilot only, finite tests do not prove infinite n. This is an
adjacent combinatorial benchmark, not the original polynomial task.

### Result: orthogonal pair

All 9 runs finished, with 864,000 training verifier calls and 1,440,000
fresh frozen evaluation calls. Zero exact passes even on single n=5.
No CEM update occurred because every group had zero reward. The chosen
DSL/policy faces a reward-starvation floor before family transfer.
No scaling repeat is warranted. The direct discriminating follow-up
below asks whether discovering each separate valid diagonal square
is possible in the same generic language, as opposed to discovering
two simultaneously and enforcing orthogonality.

### Registered follow-up (before execution): one diagonal Latin square

Remove the obligation to construct a second square and ensure pair
orthogonality; retain every other native predicate and unchanged
arithmetical DSL. This changes the task openly, not a claimed
intervention to the original pair task. Hypothesis: the constituent
construction has enough exact reward for learning, and training the same
program on multiple sizes improves held-out family reliability. Same
3 arms and seeds, same training bank and held-out bank, 24,576 verifier
calls/run (128 generations × 64 family or 192 single proposals).
Frozen policy 5,000 samples over all 8 sizes. All final full-bank
successes independently scalar replayed. No known formulas supplied.
The goal is whether tiny generic program induction can learn a
reusable mathematical family, even when pair construction remains
inaccessible. No claim this is frontier mathematical discovery.

Single-square result: exact terminal success is reachable in generic
program space without guidance. All three random runs found a program
passing every training and held-out size; single-size CEM 3/3, family
CEM 2/3. Frozen full-bank hits family 6/15,000, single 3/15,000,
random 4/15,000. No persuasive training benefit. The composed pair
objective has no hits, even though both ingredients are available.

### Final registered follow-up: shared executable program for orthogonal pair

The original pair used two independently sampled expressions, making
simultaneous success quadratic in the constituent hit rate. A generic
extra input, output selector k in {0,1}, lets a single program produce
both outputs with shared parameters. Same exact pair objective and
arithmetic instruction set, three instructions total, input
(row,col,n,k), constants unchanged. The representation changes, and
so does the number of free tokens; no claim this is a pure exploration
factor. Explicit independent witness certifies generic language can
express valid pair, but never enters random generation.
Hypothesis: shared parameterized program lowers reward-access barrier
relative to two independent programs, without a prescribed mathematical
construction. Run 2 seeds × 2 representations, 524,288 exact n=5
checks per arm/seed, random search (not learning) to isolate prior.
All hits are frozen and checked on the disjoint unseen bank; no
further training or search runs after this diagnostic.

Shared-parameter result: 0/1,048,576 paired n=5 checks for the
single-selector program and 0/1,048,576 for independent expressions.
Both DSLs express independently certified exact witnesses, so this is
finite-budget discovery failure, not representational impossibility.
The generic selector input alone does not unlock this more complex
composition at tested budget. No further search is warranted.

## Concrete mathematical family discovered

Random seed 42, in the single-square task, discovered the executable
expression `row + (row - col)`; the other computed register is unused.
Modulo n, this is `2*row-col`. It passed all eight finite tests and
the mathematical reason is that for any n coprime to 6, the map along
each row/column has slope -1 or 2 and the two diagonal slopes are 1 and 3
respectively, all units modulo n. Thus the family generalizes to every
n coprime to 6 (posthoc elementary proof, not a learned proof).
The language's arithmetic/modular representation makes this simple
family accessible to random search; no learning superiority claimed.
Candidate success vectors indicate exact finite verification, not
novel mathematical results.

Results: `results/` (pair, all-zero), `single_results/` (one square,
positive program discovery), `shared_results/` (shared selector
mechanism, all-zero). Reproduce with the scripts and arguments written
in each result file's basename; exact seeds 42,43,44 (pair and
single-square), 42,43 (shared control). Python NumPy local Mac CPU.
No external datasets, no known formula or witness passed into the
learner, no remote job.
