# Frozen NAND network execution on actual arithmetic circuits

NAND tree policies also generalized to 32-layer shared-dependency DAGs.
Test whether they execute full multi-output combinational programs: ripple
addition, schoolbook multiplication, and population count. Build circuits
using NAND alone; no training or intermediate labels. Model receives the
entire executable gate graph and input bits. Apply the existing root readout
independently to each designated output. Verify all output bits against
Python integer arithmetic on fresh random operands; report exact whole-word
greedy accuracy, product of independent output probabilities, and per-bit
accuracy. This is circuit execution, not circuit synthesis or discovering
the supplied algorithm.
