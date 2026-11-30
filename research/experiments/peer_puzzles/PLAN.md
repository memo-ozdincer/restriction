# Peer state exposure in native puzzle policies
Registered before training. Hypothesis: independently trained policies discover
complementary successful intermediate states, and peer snapshots improve
heldout task solution probabilities relative to equally difficult own snapshots
and ordinary learning. Test sliding tile, Tower of Hanoi, and two-box Sokoban
using distinct finite graphs, unchanged native terminal rewards, and a shared
generic small policy implementation. No distance/solver action in learner.
Offline BFS stratifies start roots, and exact graph recurrence evaluates all
heldout roots; independent primitive replay checks successful training paths.
Use independently seeded lineages (42–45), common ordinary checkpoint each,
source generation 128 episodes per training root. Snapshot one uniformly
sampled positive-depth nonterminal state per successful trajectory. Own/peer
banks matched on root and prefix depth, uniformly downsample to minimum counts;
same depth/index draws, half available training groups restore, no shown suffix.
Evaluate only original roots. Ordinary comparator receives additional updates
covering each learner's source-generation padded proposal budget. Also report
actual active transitions, restored-prefix lengths, snapshot counts and success
counts. Model learns only terminal outcome through group-centered REINFORCE;
no oracle in restore decisions. Same architecture/optimizer across arms.
Root-disjoint evaluation within fixed puzzle graph, not cross-family claim;
evaluation roots may occur inside training trajectories. Frozen exact
probabilities and paired seeds determine whether effect survives beyond AC.
No hyperparameter choice based on heldout treatment results. If common
competence is absent or heldout performance saturated, report qualification
failure rather than claim peer benefit. 

Prior to sampling, parent requests fixed specialization schedule as well:
600 post-fork updates own/peer restore followed by 300 ordinary root-only,
compared with persistent own/peer and full ordinary + amortized source
budget. Store exact switch curves. The policies use native legal move
masking and positional one-hot state encoding. Domains 2x3 sliding
(train exact root depths 3–10, heldout 3–18, H32), four-disk Hanoi
(train 2–8, heldout 2–15, H24), fixed two-box Sokoban (train 3–9,
heldout 3–20, H40). 600 common +900 post updates, Adam lr .008, 8 groups
of 32 candidates, 64-unit MLP; own/peer 4 of 8 groups eligible, other
groups ordinary. Exact source budget 128 episodes per training root;
if root count odd remove final root from initial training schedule to
achieve exact matching with integral ordinary updates; evaluate excludes
removed root too. One bank per policy, reused across arms. 
