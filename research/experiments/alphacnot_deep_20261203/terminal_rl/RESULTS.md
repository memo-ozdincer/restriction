# Terminal-only AlphaCNOT continuation — no teacher mismatch, still no robust consolidation

[Registered plan](PLAN.md), source [run.py](run.py), [raw results](results.json), [exact replay](replay.json.gz), [single occurrence gradient accounting](interference.json). Same actual published mixed checkpoint, paired actual terminal rewards and fresh 25-move reset training roots as previous teacher pilot, no MCTS teacher or oracle during training. 64×16 roots×8 complete native trajectories =8192 proposals per arm; only sampling/logsoftmax temperature differs. No GPU/jobs. Current-source mixed reward −1/+1, gamma .99, horizon100; released pi weights and architecture unchanged, released V frozen; new identical AdamW states due documented historical optimizer mismatch. All code local CPU, JAX0.10.2 from /tmp/alphacnot-jax. Wall training4.64s/5.67s, total23.63s, replay6.83s. All successful trajectories independently verified. One T4 training trajectory happened to reach heldout exact state, whole group excluded from gradient (but all proposal costs and terminal returns retained). Exact all-group terminal reward computed only by native environment; no distance labels until both arms finished. Raw train/eval npz and final policy files compact, SHA256SUMS.

## Matched complete terminal credit

|Arm|T1|T4|
|---|---:|---:|
|proposals|8192|8192|
|verified successes|8192|8192|
|logical policy calls|67,491|74,017|
|padded policy calls|91,520|128,128|
|complete reward-mixed groups /1024|359|971|
|valid mixed groups|359|970|
|gradient nonzero-weight decisions|25,811|71,203|
|actual padded gradient calls|65,536|120,832|
|mean native trajectory length|8.23865|9.03528|
|mean discounted native return|-6.07761|-6.81642|

Thus broader exploration supplies far more actual terminal credit, not merely exposure or a distillation target. Budget is matched proposals/updates not equal FLOPs or actual state transitions; more T4 calls and gradient work explicitly counted.

## Independent native evaluation

|Checkpoint|Fresh exact q0 mean|Fresh greedy opt/100|Fresh T4-50 opt/100|Gold exact q0 mean|Gold greedy opt/100|Gold T4-50 opt/100|
|---|---:|---:|---:|---:|---:|---:|
|Initial|.759388|76|97|.734440|77|97|
|T1|.746203|76|98|.733033|78|97|
|T4|.764599|81|98|.727571|71|97|

All greedy solve100/100. Small fresh benefit T4 not robust across banks; Gold worsens; terminal proposal success nearly saturated in all. **No scaling:** known terminal gradient comparison, no novel improvement claim.

## Exact archived pre/after update replay: rare native gates remain suppressed

First rare audit in results.json measured sampling-temperature probabilities, not comparable across arms. Correct audit replays all exact archived gradient updates (no new sampling), reconstructs initial/final pi exactly (max weight and loss error zero; max saved sampled-prob error 4.77e-7), then uses *untempered* preupdate native probability p1<.001 and exact shortest-descending gate, post hoc only.

|Occurrence class|Count|Immediate p1 increase|Final p1 increase|Median immediate p1 ratio|Median final p1 ratio|
|---|---:|---:|---:|---:|---:|
|T1 all rare descending|5|3|3|1.00176|1.2863|
|T4 all rare descending|3071|970|855|.96690|.55485|
|T4 **positive actual terminal advantage**|1561|672|536|.98916|.70486|
|T4 negative|1413|257|286|.93976|.42463|
|T4 zero|97|41|33|.98808|.52063|

T4 positive rare actions include1442 unique state/action pairs; no inflated prevalence from repeated exact same action state. Crucially the positive group is defined by **actual terminal return**, not a search prediction or oracle target. Extra access increased tremendously; typical rare native action probability still fell. A particular shortest edge may be exchangeable with others of course, so this does not prove each probability decline harms the overall objective. Aggregate native improvement was inconclusive.

### Selected raw occurrence: unique optimal terminal trajectory, actual positive credit, immediate negative movement

Deterministically select largest immediate p drop among positive advantage>1.5 and final lower. Update10, trajectory83, first move; genuine training root rows[7,17,27,30,3], exact optimum9; group actual lengths [11,11,11,9,13,14,11,15]. Unique 9-gate success path gate indices [11,0,1,6,18,15,17,4,9]. Chosen rare gate index11 (2→4), native p1=5.0586e-6, actual sampled pT4=.021313, advantage+1.586499, terminal discounted return−6.802786. Native p1 immediately decreases to4.09116e-6, ultimately4.31035e-8. Whole exact optimal-root probability also drops1.06661e-5→9.84334e-6 over this update.

Reconstruct the same weight and Adam state at that exact update, and decompose negative-loss gradient projection onto target ∇logπ1 (before optimizer), then compute individual hypothetical single Adam step from actual preupdate moments, not new training. Component sum max error8.94e-8.

|Gradient component|Projection onto native logp gradient|Projection onto sampling T4 logp gradient|Single Adam update native probability ratio, same preexisting moments|
|---|---:|---:|---:|
|Selected token alone|+154.971|+30.003|.87038|
|Other tokens same trajectory|+8.963|+1.294|.80314|
|All selected successful trajectory|+163.934|+31.297|.87465|
|Other trajectories same root group|−105.661|−27.401|.75398|
|Entire selected root group|+58.273|+3.896|.82278|
|Other task groups|−61.675|−11.897|.78864|
|All actual batch|**−3.403**|**−8.001**|.80876|
|Zero current gradient|0|0|.79897|

Competing proposals within the root and other roots reverse current gradient direction, **even before Adam**; existing optimizer momentum also independently pushes native probability down (zero-gradient step ratio .799, full .809). Thus not purely teacher weight mismatch, not purely no gradients, not solely momentum. This is a selected raw counterexample, not a population causal statement or justification to change optimizer.

**Retain:** exposure alone (even actual terminal positive gradient) does not guarantee that the particular acquired computational behavior consolidates; the exact example exposes a real competition between valid terminal-gradient trajectories. **Cull:** broad temperature-based training improvement; no methodological novelty of gradient conflict/group-relative optimization. Do not spend GPU on this small negative continuation. No further experiments.

Reproduce: /tmp/alphacnot-jax/bin/python run.py, replay.py, interference.py; all import previously documented source/weights from prior training pilot. No train/test overlap by exact root validation; one reached held-out state censored as specified, no test labels in gradient. Complete raw and final policy artifacts recorded.
