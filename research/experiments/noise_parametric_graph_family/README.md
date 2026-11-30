# Variable-size recurrent mathematical graph construction

Registered hypothesis: hidden noise may produce a reusable pairwise
construction rule from native exact graph-construction reward, whereas
previous direct shared-coordinate generator and generic executable
grammar generated no accepted graphs at n10+ even when n5 had signal.
This is an existing family with a known simple mathematical witness;
the task is discovery by a learner, not an open theorem or infeasibility
of analytical solvers. Witness function in the archived verifier tests
is never called by the trainer or passed as model input.

Exact unchanged predicate: simple connected triangle-free nonbipartite
graph, minimum degree >= 2n/5. The model generates all unordered
edges, with no supplied construction, adjacency input, labels, or local
repair. A shared recurrent edge policy reads raw normalized endpoint
coordinates (i/(n-1), j/(n-1)), plus mean hidden state of incident edge
neighbors from the complete candidate graph (not generated edges).
Coordinates and global pairwise computation are generic architectural
priors. Six tanh ticks, 16 channels, terminal binary success and
group-centered Reinforce, Adam .003. Paired ordinary/noise .3 after
1800 ordinary updates; total 3000 updates, 128 graph rollouts.
No noise at inference, no checkpoint selection.

Two registered task distributions, four seeds per arm:
- n5 only throughout, to assess pure size extrapolation to n10+.
- n5 common prefix, then cyclic n5/n10/n15 (the existing family sizes);
  ordinary/noise both see the identical task-size schedule. This
  investigates whether native competence can bootstrap harder signal;
  n20–55 remain heldout. This is separate from pure extrapolation.
Compare final exact stochastic success counts and deterministic greedy
graph across sizes n5,10,15,20,25,30,40,55; 256 fixed draw proposals per
size/tick (6,12,24), same uniforms across paired arms. Record native
training hits, mixed groups, node-tick work by size. Independent graph
predicate check with triangle/connectedness/bipartition. No new searches
if all harder sizes fail.
