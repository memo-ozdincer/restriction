# Distinct-table census supplement

The preregistered 108 draws yielded 97 distinct exact tables (8/16 binary
tables). To exceed 100 distinct tables and remove ambiguity about the binary
case, append every missing binary truth table in integer encoding order, then
two new iid tables each at cardinalities 3 and 4 using deterministic seed
820000+C with duplicate rejection. Selection depends only on table identity,
not results. Same four conditions, two paired seeds, and original exact
training/evaluation protocol. Retain all original draws and report both
draw-weighted and unique-table-weighted summaries.
