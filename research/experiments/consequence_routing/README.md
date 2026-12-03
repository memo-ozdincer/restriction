# Four-wire routing certificates for larger physical circuits

A timing conjecture led to a bound for exact search. In an ordered circuit on a line, the router can move neighboring qubits at unit cost and execute the next logical two-qubit gate when its operands are adjacent. The physical layout starts at identity and its final permutation is free. For up to four wires there is always an optimal route that moves qubits only to bring the next gate's operands closer. We compiled the entire four-wire case and used it to bound what a larger routing search must still pay.

## A consequence on a public input

The 65 two-qubit operations of QASMBench's ten-wire adder require exactly **21 adjacent swaps** at fixed order and placement. A four-interaction lookahead already produces 21. Certifying that 20 is impossible takes **713,309 expanded states** with ordinary A* and a maximum-distance bound. With the same branches, tie order, incumbent and goal, adding the four-wire bound reduces this to **810**. This is an 881-fold reduction in expanded states against this particular control. Qiskit SABRE with free scheduling also finds 21 on this adder; the gain here is the cost of *proving* optimality. [Full search paths](astar-adder_n10.json) · [Independent witness and closure audit](check.py) · [Public benchmark](https://github.com/pnnl/QASMBench/tree/357b942396d5c2b7cbc1c229c585a6ef5ccaebac/small)

| Public circuit | Exact minimum | Distance-only expansions | With four-wire bound | Seconds including per-input preparation, distance / four-wire |
|---|---:|---:|---:|---:|
| Adder, 10 wires | 21 | 713,309 | 810 | 3.77 / 0.12 |
| DNN, 8 wires | 19 | 34,298 | 34,275 | 0.05 / 0.08 |
| HHL, 7 wires | 52 | 183,102 | 147,353 | 0.17 / 0.28 |
| SAT circuit, 7 wires | 28 | 97,906 | 25,345 | 0.11 / 0.08 |
| Ising, 10 wires | 0 | 0 | 0 | 0.009 / 0.020 |

The second through fifth rows cover every remaining successfully parsed eligible larger input, selected before these A* runs. Times are one local Apple CPU run during concurrent experiments. They include subprocess startup, input-specific optimization, suffix tables and search; both methods reuse the same input and incumbent. Importing Python, compiling the C++ executable and creating the common incumbent are excluded. There is also a one-time finite-state table build (measured in overhead.json). The independent distance-only search confirmed all five minima. The additional projected next-two-interaction control produced identical expansion counts to the distance bound on these inputs. Different runtimes are possible for optimized solvers. [Accounting](overhead.json) · [Prospective sequence of tests](PLAN.md)

A closer comparison gives the size of the gain due to *combining* projections. On the adder, greedy pair-disjoint packing requires 34,501 expansions. Optimizing the choice of those disjoint projections at the root by integer programming gets down to **4,363**. Allowing fractional weights reduces this further to **810** (5.4× against the optimized integral control). On SAT the counts are 77,796 versus 25,345, on HHL 181,349 versus 147,353, and on DNN the integral control actually expands four fewer nodes, 34,271 versus 34,275. These counts carry no claim of matching the fastest specialized quantum router. [Integral adder control](astar-adder_n10-integer.json) · [Fractional adder run](astar-adder_n10.json)

## Why the certificate works

Write down an entire proposed physical execution, then erase all but four logical qubits. Each required gate on these four still executes in order. A physical swap of two retained logical qubits contributes exactly one swap to their projected route. Every other swap disappears. Consequently the minimum four-qubit cost lower-bounds how many swaps the full solution spends on pairs in that subset. Assign nonnegative weights to the subsets with total weight at most one on each logical pair. The weighted sum cannot exceed the full cost. We optimize these weights at the root, round them to exactly feasible rational values, and reuse them at each search node with the actual layout and remaining gates. The ceilings of those sums are admissible. Ordinary unrestricted four-wire dynamic programming yields the same costs. The timing theorem motivated this experiment; the pruning gain comes from the projected costs. Additive pattern databases and optimized combinations of abstraction bounds have established precedent. [Felner, Korf and Hanan](https://arxiv.org/abs/1107.0050) · [Pommerening, Röger and Helmert](https://ijcai.org/proceedings/2013/347). The adder starts with a lower bound of 18, versus 6 from any single subset and 4 from maximum distance. The solver closes the remaining gap. [Weights and bounds](certificates.json) · [A* implementation](astar.cpp)

At fixed width, a suffix is represented by its optimal additional swap cost for every current permutation, after subtracting a common offset. Starting at the zero vector, prepend every possible next interaction until no new vectors remain. Three wires yield seven vectors and four wires yield 592. At every transition the restricted just-in-time update is 1-Lipschitz on neighboring layouts. It agrees with or improves on the cost of executing immediately whenever that is legal, and already has a feasible restricted witness. Hence no prefix of arbitrary swaps can improve it. Closure proves the result for arbitrary stream length by induction. A second implementation compared unrestricted minimum Kendall distance plus suffix cost directly with the restricted recurrence on every vector and layout. It reproduced both closure counts. This concerns the specified uniform-cost line with free output placement.

Five wires break the rule. Starting in order 0,1,2,3,4, request gates (0,3), (1,4), (0,2). First exchange wires 1 and 2; this does nothing to bring 0 and 3 closer. Two further swaps leave all three requested pairs adjacent. Strict just-in-time needs four. Independent explicit state-space shortest paths reproduced both costs. [Exact boundary and actions](boundary.json)

## Failures and scope

- Exact restricted and unrestricted routing tied on every one of 21 successfully parsed public circuits of width 3–6, including the positive-cost cases. Four controls with mid-circuit operations and two QASM parser failures are recorded with reasons. A circuit with no interactions contributes an easy zero.
- The cheaper four-interaction meeting planner used 155 swaps on the five wider public inputs. Unbarriered SABRE used 128 (best of eight trials per input and test with actual decomposed single-qubit operations). The planner used 268 with lookahead disabled. SABRE may legally reorder independent gates. The exact search instead preserves the supplied total order, so ordinary SABRE can beat that restricted optimum. No deployment advantage is claimed for the meeting planner. [All paths, baselines and exclusions](meeting.json.gz)
- On the next public adder, at **28 wires**, the protected-order projection certifies only **65** swaps. Our lookahead gives 332; ordered SABRE needs 379 and ordinary unbarriered SABRE achieves 166 under its broader scheduling rules. We did not certify the 28-wire optimum. [Bounds, exact rational weights and feasible route](scale.json)
- This is a classical exact-search result. Lower bounds based on relaxed subproblems, exact quantum routing and circuit commutation are established research areas. We have not benchmarked against the best exact quantum mappers or established priority for the four-wire bound. [Ito et al. on line routing](https://arxiv.org/abs/2305.02059) · [Exact integer programming](https://doi.org/10.1145/3544563) · [Gate commutation and mapping](https://arxiv.org/abs/1907.02686)

## Reproduce

Check out QASMBench at the revision linked above, including small and large/adder_n28. Use Python 3.12, Qiskit 2.6.3, NumPy 2.5.5, SciPy 1.18.1 and a C++17 compiler. In this directory run the following, with QASMB pointing to the checkout. The search uses integer costs and fixed tie breaks. Files retain timing variation. Eight SABRE seeds are 0 through 7. No neural model, training, scheduler or GPU was used for this strand. The archived proposals started at git ad8842da with concurrent unrelated work.

```sh
python run.py "$QASMB" routes.json.gz
python meeting.py "$QASMB" meeting.json.gz
python boundary.py
python certify.py
for name in adder_n10 dnn_n8 hhl_n7 sat_n7 ising_n10; do python astar.py "$name"; done
for name in adder_n10 dnn_n8 hhl_n7 sat_n7 ising_n10; do for method in single greedy integer; do python astar.py "$name" "$method"; done; done
python check.py
python overhead.py
python scale.py "$QASMB"
```
