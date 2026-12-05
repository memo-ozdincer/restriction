# Temporal projection packing

| Windows | adder10 bound | adder28 bound |
|---:|---:|---:|
|1|18|65|
|2|17|60|
|3|18|46|
|4|14|47|
|6|14|48|
|8|15|45|
|12|13|38|

No stronger bound from equal-length temporal splitting. Independent pair weights per window do not offset losing actual start order after the first window. The result preserves every rational feasible weight and exact cost in results.json. Proof: charge each swap to its unique time window and logical pair; each window's weighted projected minimum under relaxed start is a lower bound on its actual swaps, so sum of separately rounded integer bounds is admissible. No claim on alternative stronger temporal coupling. Source uses archived exact interaction stream and recomputes 592-state four-wire closure. Local CPU only.
