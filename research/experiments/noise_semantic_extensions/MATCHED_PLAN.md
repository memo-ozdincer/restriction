# Discriminating quantified logic and fixed-point controls

The initial QBF dual-pair test at 16 variables gave 12/12 noise vs 5/12
ordinary, but duals change the prefix and truth-value frequency. Stronger
control: alternating prefix forall x1 exists y1 ...; conjunction of
equalities y_i = x_j XOR c_i. In true formulas every x_j precedes its y_i;
in false formulas one y_i must predict a later universal variable. Both
have identical quantifier prefix, number of satisfying assignments,
number/type of constraints, and remaining equality structure. Test eight
paired formulas at 8,12,16 variables, with independent truth-table
quantifier reduction. No supplied formula-solving strategy; the full
truth-value computation tree is supplied, explicitly not raw QBF solving.
For dataflow, fix unroll length to n rounds (longest simple propagation
path bound), independently verify closure and output predicted stability
against the prior round. This removes the oracle-selected stopping
time from the first frozen dataflow test. 8/32/64 variables, 16 banks.
