# Parameterized executable tree programs — CPU pilot

## Registration before search

Hypothesis: a single generic bounded program, trained against exact
terminal checks on multiple sizes, might discover reusable mathematical
construction logic rather than a distribution over individual trees.
Compare independent uniform program draws and genetic program search;
compare binary exact success with normalized and raw terminal margin
as explicitly different objectives. Compare training on two sizes
against single-size training at equal verifier-call budgets. Held-out
sizes are never scored during search.

We use a generic arithmetic expression language: integer constants 0..10,
arguments j,n,i, +,-,*, floor division, remainder, min,max, less-than,
and a conditional. For each new vertex j in 1..n-1, evaluate
P(j,n,i), reduce modulo j, attach j to that prior vertex. This gives
a legitimate tree with no motif primitive, no witness inputs or
graph-scoring operator. It is a restricted program language (no arbitrary
persistent state, recursion or graph modification). Max 31 AST nodes
and finite O(n) bounded iterations. The learner has no known witness
templates. The program can generate a family without external search.

Independently certified tasks are n=28,40 (train; targets 14,20) and
n=34,46,52 (held out; targets 17,23,26) from the established Galvin
existence family, corroborated by exact verifier prior to search.
Choosing one known family as the feasibility source deliberately
creates related tasks; a successful result is finite interpolation/
extrapolation, not arbitrary-index transfer or proof of an infinite
family. Same feasibility argument for all arms; witness structure is
not available to generator.

Pilot: 4096 verifier calls per arm, two fixed seeds 42,43. Uniform
random, binary evolution, dense normalized evolution, dense raw
evolution; single and multi-size training for each. No selection on test
results; only frozen champion evaluated on all train/test tasks.
Budget motivated by local CPU and discriminating a nonzero-signal
possibility. Stop if all-zero, rather than scale for significance.

## Completed pilot

16 runs (2 seeds x 4 algorithms/objectives x 2 training scopes),
65,536 training verifier calls. All task checks failed, all 16 frozen
champions fail every task. Binary selection never saw a reward;
champion chosen by first occurrence on all-zero ties. The normalized
objective selected stars; raw objective selected paths in every dense
arm. On single n28, raw best = -225, normalized best = -1/14; joint
raw best worst-instance margin = -441, normalized = -1/14.
Independent replay checked all 80 frozen champion graphs and scores.
Run time ~1.2–1.6 s per arm in parallel on Mac. Evolution is a simple
elitist search over arithmetic programs, not a neural policy gradient,
and raw/normalized are diagnostic terminal objectives. No claim that
unbounded program search or stronger RL would fail.

**Post-run expressive-capacity check.** A hand-translated known Galvin
family expressed within the identical 31-node DSL succeeds on all five
instances. The audit independently verifies that fact after search.
Its known construction is deliberately kept separate from and never
imported by the learner. It demonstrates representability, not that
the random generator assigns a practical probability of discovering
it. Initial random expressions have depth <=4; repeated AST mutations
can construct deeper expressions up to node cap. This sharply
distinguishes an inadequate search/learning budget on a representable
task from logical inexpressibility.

Files: run.py and results.json; independent audit.py/audit.json.
To reproduce: python3 run.py --workers 8; python3 audit.py.
