# Independent audit of sorting-prefix feasibility

**Width 28.** Keeping the first eight layers of the published 13-layer network forces at least five more comparator layers. A single required output wire suffices for the lower bound. This statement applies to the given prefix. The global depth-12 question remains open in this experiment. The original network supplies a five-layer completion. [Published construction](https://arxiv.org/abs/2511.04107) · [Prefix data and the separate support enumeration](../sort28_window/)

We checked the tenth wire (index 9), which must be one precisely when the original input has at least 19 ones. With SAT we found an original 28-bit input for each of the 480 supplied prefix outputs, then directly executed the eight layers on every input. This supplies an individually verified reachable witness for every row. In four more comparator layers, the final comparator returns either AND or OR of two values. Each of these can read at most eight original boundary wires and is a monotone function on those wires. Allowing arbitrary monotone child functions gives a superset of physical four-layer suffixes. An idle final wire is covered by feeding the same child twice.

A second SAT encoding selected two supports and searched for compatible monotone children. For an AND, each negative row must be rejected by a child that accepts every positive row. That child must read a wire that is one on the positive and zero on the negative for each positive-negative comparison it handles. These constraints suffice because the upward closure of the projected positives defines the child. Complementing inputs and outputs gives the OR test. The bounds were unsatisfiable for both top gates. Fixing one child's support limit at eight, the minimum limit on the other was **11 for AND and 13 for OR**. We constructed the resulting child functions on the selected supports and checked them on every row. This capacity threshold concerns the relaxed final gate. [Legal preimages and solver results](cut28.json) · [Larger-support witnesses](cut28_expanded.json)

Only 25 actual 28-bit inputs suffice to witness the channel-9 barrier. Removing any one of these 25 makes at least one relaxed final-gate decomposition feasible on the other 24. This is an inclusion-minimal obstruction for the relaxed test, with a source input for each row and supports for every leave-one-out witness. [Twenty-five-input obstruction](cut28_core.json)

**Width six.** The 8,561 residual sets obtainable after three legal layers separate perfectly by their histogram of Hamming weights in this census. After four layers there are 16,470 distinct residuals and 21 of 367 histograms contain both feasible and impossible two-layer completions. Even after matching the reported paths' comparator counts separately in each layer and matching total residual window size, 12 classes still contain opposite outcomes. We kept one path per residual, so additional matches using alternative paths may exist. [Three-layer census](partial6d3.json) · [Four-layer census and paired prefixes](partial6d4.json)

The two most closely matched saved examples in the stronger comparison have eleven of twelve residual words in common. Only integer 50 in the successful case changes to 44 in the unsuccessful one. Wire zero is the least significant bit. Both private words individually admit exactly **1,420** two-layer suffixes. Every weight class separately admits exactly the same number in both states, including 300 suffixes for the weight-two rows. The eleven common words together admit 36 suffixes. Four of them sort word 50. Zero sort word 44. The incompatible words 16, 24, 40, 44 illustrate the obstruction. Every subset of three words in the unsuccessful twelve-word case has a completion. Exact intersection is already inexpensive here. [Common suffixes and witnesses](witness.json)

**Original panel audit.** All 8,375 recorded suffix counts on six and eight wires agreed with a second implementation. Output sets were independently executed for one prefix per distinct residual. The two implementations enumerate the same finite family of layer pairs; one uses scalar list comparisons and padded byte masks. At six wires, all 310 distinct infeasible residual sets have minimum conflicting subset size three (28 sets) or four (282). The first 32 distinct infeasible eight-wire sets have minima three (14 sets) or four (18). These counts include only the prespecified full-matching panels, with the eight-wire core analysis limited to its slice. Exhaustively testing 29,260 arbitrary triples among the 57 six-wire unsorted words found 153 impossible triples. At every width, any two binary words can be sorted within two layers: one layer sorts the first by matching misplaced ones to misplaced zeros; the next sorts the second and preserves the sorted first. [Six-wire raw witnesses](audit6.json) · [Eight-wire raw witnesses](audit8.json) · [Exactly minimized sizes](minimum_sizes.json) · [Corrected deletion cores for six wires](final6.json) and [eight wires](final8.json)

## Reproduction

Local arm64 CPU. Python standard library for small-width experiments. The 28-wire SAT audit used python-sat 1.9.dev25 with CaDiCaL 1.9.5. Hypotheses and follow-up decisions were saved before issuing each search. Prefix data come from the sibling probe. No training or accelerator allocation was involved.

```sh
python3 audit.py 6
python3 audit.py 8
python3 finish.py
python3 partial.py 3
python3 partial.py 4
python3 witness.py
python cut28.py
```
