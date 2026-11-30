# Genuine combinatorial search: terminal-only graph MaxCut and MIS

**Preregistered question:** does hidden noise induce a scalable *search/heuristic*
capability, rather than simply stable execution of a given operation DAG?
Graph MaxCut and maximum independent set (MIS) are NP-hard optimization tasks;
the network receives the problem graph, never a solution graph, labels,
an algorithm trace, or optimum. These are empirical approximation tests,
not a claim of solving NP-complete decision problems or P=NP.

- Train separately on uniformly generated simple cubic graphs at sizes
  8,12,16,20 (random configuration-model pairing conditioned on simplicity).
  8 independently trained seeds 42–49 per objective. Same randomized node
  features and graphs shared by the 8 rollout replicas of each task.
- A single 16-channel tied recurrent GNN reads node feature (one N(0,1)
  symmetry-breaking coordinate and scaled degree), self state and mean
  neighbor state; six synchronous tanh updates. One independent Bernoulli
  action per vertex at the final tick. No interim scoring, search actions,
  repair, or solution-derived features. Group-centered policy gradient,
  Adam .003, 24 tasks x 8 rollouts, 3000 updates. Common ordinary prefix
  of 1800 updates; matched continuation ordinary vs independent Gaussian
  hidden-state noise .3 per coordinate/tick/replica. All runs retained.
- Terminal reward: MaxCut = fraction of edges cut; MIS = selected fraction
  iff no edge has both endpoints selected, otherwise exactly zero. Terminal
  reward verified independently on every sampled action. This is dense
  terminal optimization for MaxCut, sparse terminal feasibility for MIS.
- Frozen no-noise inference on 16 fixed held-out graphs each at n=16,20,32,
  64,128,256, plus 16 bipartite cubic and 16 ER sparse graphs at n=32,128.
  Eight predeclared feature variants / graph, sampled shares fixed action
  uniforms; greedy and sampled terminal scores at 6,12,24 ticks. Primary
  compare greedy verified objective at 12 ticks, cubic n=128/256, paired
  seed mean and per-graph best-of-eight. Report MIS validity & valid size
  separately, not just size of infeasible subsets.
- Independent oracle exhaustive enumeration on small held-out n=16,20.
  Reference baselines: threshold-random subsets/partitions with same
  feature variants; MaxCut deterministic positive-gain vertex flips from
  random starts and Laplacian spectral bipartition + 1-flip refinement;
  MIS random-priority maximal independent set and min-current-degree greedy.
  Larger instances report raw scores versus feasible baselines and loose
  valid upper bounds, not optimum claims. Training never queries these.
- Fixed end checkpoint. Keep all native/hard-case failures. Counts and
  exact fork hash, generated graph/feature streams and node-tick budgets
  audited. This is a deliberately simple credible recurrent message-passing
  heuristic, not an exact reproduction of a published learning solver.
