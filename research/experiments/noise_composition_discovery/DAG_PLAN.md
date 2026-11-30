# Frozen straight-line program transfer

The strong tree results motivate an independent structural test: can policies
trained solely on tiny trees execute a shared-dependency DAG? Sample layered
straight-line programs (16 or 32 layers, up to 16 registers per layer), each
instruction consumes two prior-layer registers; prune unreachable instructions.
The exact terminal value is calculated by direct topological interpretation
and independently recursive memoized evaluation. Class-balanced rejection
sampling of operands/operators conditional on the fixed DAG topology, matched
2(D+1) ticks, no retraining. Test successful min/max, set, cyclic tournament,
bounded min-plus and NAND policies. Count programs containing real reuse.
