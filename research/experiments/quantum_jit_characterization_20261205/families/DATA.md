# Input and reproduction

- NetworkX 3.4.2 graph_atlas_g() provides connected width7 inputs (853). `uv run --no-project --with networkx==3.4.2 python inputs.py` regenerates them and targeted width6–9 families.
- Brendan McKay, Combinatorial Data, graph8c.g6/graph9c.g6, retrieved 2026-12-05 from https://users.cecs.anu.edu.au/~bdm/data/graphs.html under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Original unmodified graph8c.g6 and losslessly compressed graph9c.g6.gz included. inputs8/9 translate graph6 to explicit pair-bit masks. Width9 decoder supports compressed graph6.
- C++17 compile each of census.cpp, minimum.cpp, anticipation.cpp, local2.cpp with -O3; feed appropriate inputs.txt (for width7 filter atlas), inputs8.txt or decompressed inputs9.txt.gz. Slurm scripts record exact remote commands and hashes. local2.cpp makes no factorial layout enumeration.
- verify_summary.py checks family classification against every graph output; verify_anticipation.py independently replays all three max-budget cases. For compressed width9, `gzip -dc inputs9.txt.gz | ./local2`. `python3 decode9.py` regenerates exact input list.
- Raw logs record one row per graph. All 261,080 width9 inputs and output rows preserved in compressed archive; uncompressed9.sha256 lists original SHA-256 digests.
