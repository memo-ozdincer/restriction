# Semantically neutral actual-backend steering
Registered PLAN.md. 12 public width16/32 roots, grid SABRE, fixed I/O as preceding hardware probe, initial logically shortest unrestricted finished candidate. Every neutral modification preserves exact GF2 target; all real emitted redundant CX charged, actual topology-native routes verified. 64 backend calls per arm, 12×4×64=3,072 complete candidate routes plus 12×4×8=384 fresh replay calls. Compare independent seed sweep, random neutral modifications from initial candidate, adaptive neutral hill climbing (commute, insert/delete adjacent identical CNOT pair), and adaptive commute-only. Objective native CX lexicographic native depth. This is an actual solver feedback search, not learned policy/ML training.

| Method | Sum best native CX | Sum depth at selected count-best | Count wins/losses vs seed sweep | Charged wall seconds | Fresh common 8-seed mean CX summed across roots |
|---|---:|---:|---:|---:|---:|
|seed sweep|15,139|5,293|—|8.69|16,849|
|random neutral|15,315|5,391|2/9|9.32|16,809|
|adaptive neutral|15,291|5,330|4/8|9.69|17,016|
|adaptive commute|**15,019**|**5,185**|7/4|9.90|16,855|

KMS direct topology-aware grid-path baseline count sum14,736, with much lower depth; best native synthesis remains strong. Adaptive commute-only yields modest fixed-seed 0.79% count savings and 7 root wins, but is slower and the advantage disappears on identical fresh seed replay. Adaptive neutral insertion/deletion worse. 8/12 adaptive neutral selected constructions are longer than original; some actual fixed-seed outputs improve despite paying additional redundant gates, but not a general stable basin discovery.

Concrete example logical length153 unchanged on AES32, adaptive commute/neutral reaches 1191 physical CX vs seed sweep1263 (5.7% lower best). This is a public linear circuit benchmark and exact implementation cost, not security research or cryptanalysis. Root-specific wins/losses and chosen transforms retained. We do not equate one fixed-seed solver win with transferable learned structure. The strongest finding here is a falsification: neutral solver-steering can produce an attractive best output but its fresh-seed expectation is not robustly better than a seed sweep.

All emitted candidates checked at runtime; independent matrix reconstruction and native adjacency/depth validation of all 48 selected winners and 12 KMS witnesses (audit.py, audit.json) complete. Logs preserve history; source archive checksum inherited and copied in source.sha256. Local Qiskit 2.6.2 and Python, no cluster allocation. Reproduction from repo: /tmp/alpha-qiskit/bin/python run.py, then audit.py; use same installed versions. The old fixed-seed hardware Pareto result motivates distinct future learned topology-native construction and downstream-aware objectives, not more of this specific hill climb.
