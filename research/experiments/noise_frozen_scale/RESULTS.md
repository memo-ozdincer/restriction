# Frozen NAND scale and semantics

Eight policies (four paired initialization seeds), trained only on <=15-node NAND trees. No retraining; inference noise disabled. Every circuit independently verified against reference arithmetic or graph oracle. Each row shares the same small fixed input bank across policies. Greedy whole-output accuracy and independent categorical sampling probability are distinct.

| Circuit | Width | Topology | Rewrite | Gates | Depth | Outputs | Irrelevant nodes | Ordinary exact | Noise exact | Noise expected |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| add | 64 | prefix | none | 2,887 | 28 | 65 | 126 | 0/32 | 32/32 | 99.640% |
| add | 256 | prefix | none | 15,111 | 36 | 257 | 510 | 0/32 | 29/32 | 89.516% |
| add | 1024 | prefix | none | 74,759 | 44 | 1025 | 2,046 | 0/32 | 24/32 | 71.347% |
| add | 64 | ripple | none | 960 | 259 | 65 | 0 | 0/16 | 16/16 | 99.639% |
| add | 256 | ripple | none | 3,840 | 1027 | 257 | 0 | 0/16 | 16/16 | 98.597% |
| mul | 16 | carrysave | none | 4,937 | 130 | 32 | 149 | 0/32 | 32/32 | 99.823% |
| mul | 32 | carrysave | none | 18,944 | 246 | 64 | 227 | 0/32 | 32/32 | 99.648% |
| mul | 64 | carrysave | none | 73,511 | 474 | 128 | 369 | 0/32 | 32/32 | 99.297% |
| mul | 16 | school | none | 8,704 | 222 | 32 | 624 | 0/16 | 16/16 | 99.825% |
| pop | 128 | prefix | none | 3,786 | 73 | 8 | 240 | 0/32 | 32/32 | 99.957% |
| pop | 512 | prefix | none | 15,779 | 101 | 10 | 1,004 | 0/32 | 31/32 | 96.824% |
| pop | 2048 | prefix | none | 63,979 | 133 | 12 | 4,072 | 0/32 | 28/32 | 87.444% |
| sort | 16 | bitonic | none | 6,720 | 230 | 64 | 0 | 0/32 | 32/32 | 99.638% |
| sort | 32 | bitonic | none | 20,160 | 345 | 128 | 0 | 0/32 | 32/32 | 99.284% |
| sort | 64 | bitonic | none | 56,448 | 483 | 256 | 0 | 0/32 | 32/32 | 98.589% |
| mod | 16 | prefix | none | 1,084 | 59 | 16 | 88 | 0/32 | 32/32 | 99.927% |
| mod | 64 | prefix | none | 6,092 | 163 | 64 | 294 | 0/32 | 32/32 | 99.705% |
| mod | 256 | prefix | none | 31,500 | 555 | 256 | 1,076 | 0/32 | 32/32 | 98.821% |
| select | 16 | mux | none | 480 | 9 | 8 | 1 | 0/64 | 64/64 | 99.954% |
| select | 64 | mux | none | 2,016 | 13 | 8 | 1 | 0/64 | 64/64 | 99.596% |
| select | 256 | mux | none | 8,160 | 17 | 8 | 1 | 0/64 | 63/64 | 98.274% |
| dag | 100 | 10-4-0 | none | 100 | 10 | 4 | 69 | 25/32 | 32/32 | 99.981% |
| dag | 1000 | 10-16-0 | none | 1,000 | 10 | 16 | 412 | 23/32 | 32/32 | 99.920% |
| dag | 10000 | 10-16-0 | none | 10,000 | 10 | 16 | 6,598 | 20/32 | 32/32 | 99.921% |
| dag | 100000 | 10-16-0 | none | 100,000 | 10 | 16 | 89,152 | 10/16 | 16/16 | 99.919% |
| dag | 10000 | 50-16-0 | none | 10,000 | 50 | 16 | 2,655 | 29/32 | 32/32 | 99.924% |
| dag | 10000 | 100-16-0 | none | 10,000 | 100 | 16 | 2,157 | 29/32 | 32/32 | 99.924% |
| dag | 100000 | 10-256-0 | none | 100,000 | 10 | 256 | 61,402 | 4/16 | 16/16 | 98.719% |
| dag | 10000 | 10-16-1 | none | 10,000 | 10 | 16 | 9,358 | 29/32 | 32/32 | 99.923% |
| add | 64 | prefix | permute | 2,887 | 28 | 65 | 126 | 0/32 | 32/32 | 99.640% |
| add | 64 | prefix | double | 3,017 | 30 | 65 | 126 | 0/32 | 32/32 | 99.703% |
| add | 64 | prefix | junk | 5,903 | 28 | 65 | 3,142 | 0/32 | 32/32 | 99.640% |
| add | 1024 | ripple | none | 15,360 | 4099 | 1025 | 0 | 0/8 | 8/8 | 94.519% |
| allgates | 100000 | 10-16-0 | none | 100,000 | 10 | 100000 | 1 | 4/16 | 16/16 | 0.669% |
| allgates | 100000 | 100-16-0 | none | 100,000 | 100 | 100000 | 1 | 3/16 | 16/16 | 1.082% |
| cartesian | 16 | pair | none | 512 | 2 | 256 | 1 | 32/32 | 32/32 | 98.736% |
| relation | 8 | compose | none | 2,368 | 8 | 64 | 1 | 8/32 | 32/32 | 99.640% |
| relation | 16 | compose | none | 19,712 | 10 | 256 | 1 | 8/32 | 32/32 | 98.698% |
| closure | 8 | floyd | none | 2,561 | 33 | 64 | 8 | 8/32 | 32/32 | 99.656% |
| closure | 16 | floyd | none | 20,481 | 65 | 256 | 16 | 0/32 | 32/32 | 98.660% |
| closure | 32 | floyd | none | 163,841 | 129 | 1024 | 32 | 0/16 | 16/16 | 95.022% |

## Limitations and conclusions

All-gate DAG tests at 100,000 gates avoid a shallow output-cone loophole: every gate is scored (one unused constant input). All 16 policy/input executions in each of the two depth settings were greedy-perfect, but independently sampling every output gives only about 0.67% and 1.08% whole-vector correctness, respectively. This is a deterministic execution result, not a guarantee of arbitrary-length stochastic accuracy.
1024-bit prefix addition and large population count exhibit real greedy failures. In contrast, the much deeper 1024-bit ripple adder was perfect on two fresh input pairs per policy. The two-channel models also solve all tested prefix adders; see capacity study. No monotone size-only error bound is established.
Gate relabeling and disconnected junk give identical greedy outcomes; double negation preserves correct outputs. Random DAG size, depth, final outputs and hot-parent fanout are varied, with realized fanout, reuse and irrelevant node counts in JSON. Reconvergence is measured but not fully independently controlled from topology. Sorting is four-bit keys and a supplied bitonic sorting network. Modular arithmetic is addition modulo 2^w−1. All algorithm structures are supplied; no algorithm synthesis claim.
