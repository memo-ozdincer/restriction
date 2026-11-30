# Graph-algorithm discovery screen

Hypothesis: independent hidden noise can improve scale transfer of a recurrent
terminal-only learned graph algorithm, not only expression trees. Three tasks:
whether a source is connected to query vertex 0, which of two sources is closer
to query 0 (or tie), and distance from query 0 to marked source modulo three.
Undirected graphs, local shared recurrent message passing with sum aggregation,
no distances or intermediate labels supplied. Train on 5–8 vertices and
six ticks, root eccentricity at most five. Compare ordinary vs noise .3 after
common 1800 update prefix, same 3000 updates, 24 tasks x 8 rollouts, 16 channels,
Adam .003. Three seeds. Evaluate noise-free on new native graphs, 32/128-node
random sparse graphs, 32/128-node paths, and balanced target labels conditional
on graph topology. Reachability uses two disconnected components. For paths,
distance is genuinely scaled. Report negative results and native competence.

Nearest-source queries permit co-located sources in all splits.
