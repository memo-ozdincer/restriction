# Parametric graph construction: discover a family, not one object

## Registered hypothesis (before execution)

A bounded executable mathematical construction can transfer beyond its
training instances more effectively than a direct adjacency generator,
because arithmetic and compositional reuse can be expressed in a compact
program. Test on exact benign graph construction before the much sparser
tree-polynomial double-violation tasks. This is not a reproduction of
PatternBoost, nor a binary-RL intervention on a fixed original task.

For input n, output a simple connected graph on n vertices: triangle-free,
non-bipartite, minimum degree at least 2n/5. Train n=5,10,15; hold out
n=20,25,30,40,55. All are independently feasible (offline certificate:
balanced blow-up of the 5-cycle; this is an audit only, not supplied to any
learner, DSL, initialization, or reward). The score is the count of exact
successful instances in each train bundle; no partial graph score or
reward for symmetry/size/degree beyond the terminal acceptance predicate.
The language is a generic bounded integer/Boolean expression over the
two vertex indices and n, executed at each unordered vertex pair. It has
no graph-family, motif, or construction-specific primitives. Its
pairwise deterministic interface restricts general programs: it cannot
store arbitrary graph state or implement unrestricted algorithms.

Compare (1) expression-tree mutation/elite evolution, (2) independent
random expressions from the same grammar, and (3) a size-conditioned
stochastic direct edge generator sharing normalized grid and raw vertex
coordinate logits across sizes. All use the same exact number of graph
checks, same train instances, three paired seeds, no test-time local
search, no evaluation data in model selection. The direct generator has a
different representation/optimization geometry; this is a task-level
comparison, not a one-factor causal RL contrast. Evolution is optimization
by exact terminal reward, not a policy-gradient algorithm; direct policy
uses terminal Bernoulli REINFORCE. Evaluate the one selected program on
all held-out sizes and evaluate direct independent samples at each size.
Record complete candidate/check budgets, first success by size, best
training score, test success, and program expression. Failure to find a
family at this budget is informative and not proof of impossibility.

## Follow-up hypothesis registered after the zero-signal pilot

The original broad random grammar produced no positive programs in any
of 3x12,288 proposals, so its elite-evolution learner received no usable
signal. This might be a *program-space access* problem, not a lack of
representability in the language. A deterministic generic bounded
enumerator will search left-linear arithmetic expressions using the
same variables and constants and binary operations, with terminal
equality to constants. It deduplicates expressions by exact semantic
vectors on training inputs only; it checks n=5 first and rejects if
that graph fails the predicate, since the desired program must solve
all three training sizes. This is explicitly systematic program search
not an RL result, has different proposal support, and uses short-circuit
exact verification with all n=5 candidate checks counted. It supplies
no graph templates to the search. Decision: if a compact qualifying
program is found, evaluate it on heldout sizes once and stop; the
comparison establishes a useful expressivity/access diagnostic, not
an advantage over direct learning at matched search compute.

## Completed results

Nine local CPU runs, 12,288 training bundles each and 36,864 exact
train graph checks/run, 331,776 total. Three seeds per method.
All random-expression and evolution runs found 0 successes at all
training sizes, and zero at all held-out sizes. Evolution never
obtained positive elite proposals, so its search stream is identical
to random search for each paired seed (not independent evidence).
Direct terminal REINFORCE found 423 successful n=5 samples across
seeds, zero at n=10,15, zero at all 1,920 heldout samples. PRNGs,
complete results and source hash preserved in results.json.
No heldout size was used for training or selection. Direct stochastic
policy was evaluated 128 times per heldout size, programs once each.

The generic arithmetic-chain enumeration considered 104,066 distinct
semantic vectors across all training vertex pairs, and 1,770,178
graph checks (includes the finite n=5 exact-verifier lookup table).
It found 32 programs accepted at n=5; none solved the entire training
bundle. The first positive expression is
((j-i) bitwise-and -2) == 2. This is an independently discovered
small-size expression, not an extrapolating construction. The cap
at depth 3 (65,000 new distinct semantic vectors) was reached before
exhausting the language. No heldout evaluation was used for selection.

**Post-run expressivity audit:** translate the known offline feasibility
certificate into the same grammar: ((j-i)%5)%3 == 1 (nine AST nodes,
under 64-node limit). It verifies all train and all five heldout sizes.
This witness was not supplied to random/evolution or enumeration,
and is not a learned discovery. It establishes that even a simple
compact successful program is inside the language, while these
finite search methods did not discover it. The negative result is
about search/access and sparse program reward, not impossibility of
representing the desired family. No further runs launched.

Two independent tests cross-checked the native verifier against full
triangle enumeration, Boolean transitive closure and exhaustive binary
vertex-color assignments on random n=5/10 graphs, and tested the DSL
interpreter and mutation on random expressions. The offline graph
family and post-run DSL witness both passed exact verification on
all eight instances.

Note on direct architecture: as implemented, only shared normalized
grid interpolation logits were used (not additional raw vertex
coordinate logits originally contemplated in the registration).
This narrower baseline did receive n=5 reward but remains a weaker,
non-symbolic representation; no isolated architecture claim.
