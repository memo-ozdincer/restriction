# Registered finite-operation table experiment

Hypothesis: internal training noise improves extrapolation of learned finite
binary operations across otherwise unrelated tables, and may reduce required
width. 108 predetermined tables: for each cardinality 2,3,4,8,16,32, five iid,
five symmetric, five symmetric idempotent, and three associative controls
(addition, multiplication modulo cardinality, min). Duplicates are retained
as predetermined draws and identified by exact table hash. Inspect realized
associativity, commutativity, idempotence, identity and output entropy;
do not select by native or held-out success. Two paired seeds, four arms:
terminal RL, terminal RL with internal noise .3, output-supervised CE,
output-supervised CE with internal noise .3. Ordinary common prefix 1800
updates within each objective, then 1200 continuation; trees depth 1–3,
6 recurrent ticks, 24 distinct tasks x 8 replicas, width16. Same examples,
updates, node-ticks and random initialization across objectives; CE gets
the correct terminal label while RL gets only correctness of its sampled
action. No intermediate target. Natural iid uniform leaf values, no class
balancing; report class distributions and majority baseline. Evaluation
frozen without noise, depth3 at 6 ticks, depth5,8,12 at 2(D+1) ticks,
irregular256 leaves and shared DAG depth32. Record every run and table.
This tests generality and where native learning fails; result informs which
operations can justify capacity experiments. No claim of novelty based on
unverified provided literature.
