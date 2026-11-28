# Parametric mathematical construction: council pilots

Hypothesis: a learner allowed to express an executable construction
algorithm may discover reusable mathematical principles that an
individual-object generator cannot. This is a new task definition,
not an intervention-only comparison with the prior tree generator.

Primary outcome: exact verified outputs of the *same* discovered
program on independently held-out instance parameters, without
search or assistance at evaluation. A finite held-out test is not
a mathematical proof of correctness on an infinite family.

Three independent CPU pilots are being designed and executed by
the council, using generic bounded program languages and exact
verifiers. They may use different benign mathematical construction
tasks if the hard tree witness objectives are inaccessible. Known
analytical solutions may establish feasibility, not be supplied as
construction templates, seeds or reward motifs. Register each concrete
hypothesis and compute budget before running. Report successes,
failures, verifier and program execution costs; distinguish evolutionary
search from policy-gradient RL. No mechanism presumed superior.

## Completed council experiments

All three pilots and discriminating followups completed locally:
47 stochastic search/learning runs plus one deterministic enumerator.
3,579,648 training/search verifier checks across stochastic runs
(excludes frozen evaluation; different tasks and unit costs). The
enumerator records 1,770,178 checks including its exact lookup table.

| Task | Outcome |
|---|---|
| Tree log-concavity family, five feasible parameters | 0/65,536 training checks, 0/80 frozen champion instances. Raw path and normalized star traps recur in program space. Post-run 31-node Galvin program verifies all five, so DSL expressibility established. |
| Triangle-free connected non-bipartite graph family, minimum degree 2n/5 | Random and evolutionary DSL zero; direct terminal PG 423 successes n5, zero n10/n15, 0/1920 held-out. Generic bounded enumeration finds 32 n5 positives but no full family. Post-run witness nine AST nodes verifies all eight sizes. |
| Two orthogonal diagonal Latin squares | 0/864,000 training checks; 0/1.44M fresh checks. |
| Single diagonal Latin square | Random 3/3, single-size CEM 3/3, multi-size CEM 2/3 champion programs pass all eight sizes. Frozen full-bank samples random 4/15000, single 3/15000, multi 6/15000. No compelling learning advantage. |
| Shared-selector orthogonal pair program | 0/1,048,576 checks, independent pair control 0/1,048,576. Both representable via exact known witness. |

One random single-square program yields L(i,j;n)=(2i-j) mod n,
valid for all n coprime to 6 by elementary modular argument. It
was not supplied, and demonstrates genuine execution across sizes,
but is known elementary math, not a new result or RL superiority.
The study distinguishes a language that can express a concise
verified mathematical family from a learner able to discover it.
The harder tasks remain inaccessible at tested budgets; simply
moving to program space does not manufacture useful learning
signals. Do not interpret fixed-budget zero as impossibility.
No further scaling solely for replication.

Reports: [tree programs](experiments/parametric_tree_program/README.md),
[graph family](experiments/parametric_tree_transfer/README.md),
[Latin square family](experiments/parametric_family_diagnostic/README.md).
