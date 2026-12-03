# Actual sampled terminal RL acquires a reusable parallel computation — only after p1 competition removed
**Strong result:** old 44,096-parameter all-node attention architecture, train ONLY n4 p2 with binary whole-map terminal reward, sampled 128 complete maps per root, no p1 task, no per-node reward/label or process target. One fixed seed42 acquires exact pointer doubling 128/128 on n4 cycle/random, 127/128 changed-answer pairs, frozen ≥127/128 on all n6/8/16 p2 banks. Own predictions + classical collision margin and score-only local swaps externally compose it into exact n64,p32 on all128 each cycle/random/changed pairs. This is genuine reward-only learning of a useful learned local parallel operator, not native long-depth generalization. Original same p2 stream with additional p1 task fails. At n256 p128 even external corrected composition fails majority; no further scale/training.

## 1. Controlled acquisition from scratch
[Registered PLAN](PLAN.md). Actual old static-key model, globally attended shuffled map records with fresh random10-bit IDs and no explicit pointer lookup. T=0 for native p1 readout, T=1 for one parallel doubling p2; no target paths. Every root independently generated mix uniform permutations/single cycles. Original proposed curriculum n4 3000 updates → n4/6 2000 → n4/6/8 2000 gated. B32, G128 complete-map sample proposals; all sampled maps from one deterministic forward per root. Reward1 only if every sampled row matches exact final map, otherwise0. Actual group-standardized advantages multiplied by summed log probabilities of sampled map. Loss/action-count implementation checked against expanded score-function loss and gradient; target labels consumed only inside terminal verifier for sampled RL. Analytic expected-reward comparison explicitly computes product of target final categorical probabilities (oracle label access, not sampled RL, differs root weighting from group-normalized objective); CE comparison explicitly terminal labels. Paired seeds42/43, same architecture/init/data, AdamW .001, fp32, no noise. No claims equal sampled-compute: same unique roots/updates, reward-only many complete-map proposals, no repeated model forward. 
Stage1 n4 exact whole maps /128:
|Condition|Seed|p1 cycle/random|p2 cycle/random|changed pair both|stage gate|
|---|---:|---:|---:|---:|---|
|Sampled RL|42|128/128|0/6|0|fail|
|Sampled RL|43|128/128|0/44|0|fail|
|Analytic expected reward|42|128/128|0/6|0|fail|
|Analytic expected reward|43|128/128|0/6|0|fail|
|Terminal CE|42|128/128|128/128|128|pass|
|Terminal CE|43|128/128|128/128|128|pass|

Only CE proceeds fixed later stages, both qualify n8 p1 and p2. Stage3 CE42 p2 cycle127/128 random127/128 changed pair128/128; CE43 all128/128. Exact expected reward failure indicates stochastic gradient variance alone is not sufficient explanation; reward objective can concentrate on easy successes, though exact objective root weighting differs. No extra RL curriculum steps after native failure.

### Exact raw replay of both failed sampled models
[Registered AUDIT_PLAN](AUDIT_PLAN.md); all 6,000 updates replayed from pristine initialization, all action/reward/data hashes, stored actual sampled trajectories, losses and final model digests exactly match. Entire pre/post expected whole success q on training roots and fixed p2 audit panel archived. Separate p1 vs p2 actual groups:
|Seed/task|Updates|Proposals|Verified successes|Mixed reward root groups|Mixed groups q immediately decreased / increased|
|---|---:|---:|---:|---:|---:|
|42 p1|1527|6,254,592|6,129,619|3,091|60/3031|
|42 p2|1473|6,033,408|124,053|264|37/227|
|43 p1|1458|5,971,968|5,852,049|3,148|70/3077|
|43 p2|1542|6,316,032|1,238,310|1,128|73/1055|

Both p2 had actual successful terminal trajectories, not simply zero reward. Seed42 p2 mixed groups by 750-update quarter227/27/7/3, mean q before update .0200/.0210/.0180/.0233; p1 q .9198→.99996. Fixed heldout p2 panel q .00397 at init→5.46e-22 endpoint. Example late p2 seed42 update2339 actual127/128 successes, q .9961→.9951, but the map is identity (shortcut), not interesting doubling. Seed43 similarly high reward for identity after two-cycle map; heldout cycle p2 fails entirely. Thus mixed objective is able to execute and reward trivial whole solutions while almost never learning needed operator. Most positive groups q increases; don't infer universal within-update negative gradient or mathematical proof of competition. The task-distribution ablation below is the causal test.

## 2. Remove independent p1 task, SAME p2 proposal budget and actual inputs/uniforms
[Registered P2_ONLY_PLAN](P2_ONLY_PLAN.md) after raw evidence. One fixed first seed42, old pristine init, same original 3000-root-batch stream but OMIT all p1 optimizer/model calls; consume only original random draws to keep exact p2 data and uniforms aligned. Same 1,473 p2 updates, 47,136 roots,6,033,408 sampled whole-map proposals, same p2 block-node ticks188,544 and attention-pair ticks754,176. Fewer overall optimizer/input/decoder calls, Adam momentum history differs as necessary; never call p1 reward/objective. Actual verifier and sampling unchanged. 
|Outcome|Mixed p1+p2 (matched p2 subset)|p2-only from scratch|
|---|---:|---:|
|p2 verified successes /6,033,408|124,053|**5,686,523**|
|p2 mixed groups|264|**5,168**|
|n4 p2 cycle /128|0|**128**|
|n4 p2 random /128|6|**128**|
|n4 changed pair both /128|0|**127**|
|n4 p1 cycle/random|128/128|0/0 (not trained)|

Mean p2 exact expected success climbs .270 first100 updates →.945 next100→.982 next100→.9994 final73; actual ~94.25% of all six million proposals successful, including initial acquisition. This is not lucky sampling on tiny maps: frozen exact p2 results on fresh random-labelled maps, **no p2 training beyond n4**:
|Nodes|Cycle exact /128|Random exact /128|
|---:|---:|---:|
|6|127|128|
|8|127|127|
|16|127|127|
|64|99|97|

Learned real parallel doubling primitive from binary terminal reward, with no supplied next-pointer order or partial rewards. No claim RL is better than CE overall: CE learns both tasks, and full CE curriculum larger train sizes yields stronger local operation. No claim unique cause exactly gradient interference: removing p1 also changes optimizer trajectory, but p2-specific proposal count and inputs identical; this decisively identifies multitask dependence rather than need more p2 rollouts in this matched seed. Full exact replay of all1,473 p2-only updates from pristine weights, every archived action/reward/uniform/data digest/loss/final model hash match ([exact_replay.json](p2-only-42/exact_replay.json)).

## 3. Frozen external computational reuse, not native recurrence
The same p2-only model never trained p1, so external composition starts from actual original input map f, then feeds own predicted p2 map (not oracle intermediate). Native long recurrence p4,p8,p16,p32 all0/128 n64; external independent greedy refresh p4/p8/p16/p32 cycle69/63/58/48. This confirms known distinction between learned local operation and reuse of native latent states.

Registered [P2_COLLISION_PLAN](P2_COLLISION_PLAN.md) after genuine sampled RL success: no training. Same score-only classical collision margin and optional up to8 strictly positive score-improving two-row exchanges (exact rule copied from root reuse_collision_pilot/swap.py; source SHA retained). These use model logits only, never true labels, but explicitly enforce a permutation grammar and external doubling schedule. No claim autonomous inference/novel decoder. Same n64 p16/p32 previously locked cycle banks and fresh random/rewired pairs.
|Power on n64|Greedy own refresh cycle/random/changed both /128|Collision margin refresh|Margin + swaps refresh|
|---:|---:|---:|---:|
|2|95/99/95|128/128/127|**128/128/128**|
|16|58/49/49|128/127/128|**128/128/128**|
|32|48/54/35|128/128/126|**128/128/128**|

All 128 cycles and random n64 p32 exactly solved using FIVE learned parallel calls on model's own intermediate map; score-only swaps required none on those banks (margin already perfect), needed for changed pair failures. Fresh n256 p128 bounded16 each cycle/random/paired: margin0/1/1, margin+swaps4/7/5. Thus local operator confidence under wider ID crowding is insufficient at n256. **Cull larger ambition for this checkpoint.** Actual n1024 originally preregistered after n64 gate, but stopped expensive frozen evaluator after concrete n256 failure and documented additional operational gate, no result claimed on unfinished n1024. See [FAST_DECODER_NOTE](FAST_DECODER_NOTE.md); exact-equivalent faster residual decoder matched original on164 cases incl ties and actual logits. Relevant completed banks rerun exactly; no additional training or decoder tuning. 
n64 p32 per128 bank block-node40,960, attention pair and readout pair2,621,440; margin+swap adds2,621,440 exchange-score entries per cycle or random bank (one no-positive-gain scan per stage), actual elapsed ~.54/.59s; margin alone ~.47/.42s. n256 p128 margin+swap example adds14.55M/15.73M exchange entries across16 cycle/random maps, actual110/128 swaps. Classical pointer jumping exact trivial ceiling O(n log p) indexed reads, orders less work than dense attention and external decoder. No classical speed claim.

### CE control frozen outcomes
CE actual same n4/6/8 curriculum (not terminal RL), both native n64 p32 0/128. CE42 greedy refresh8/10/6 cycle/random/pair, same collision margin123/121/119; CE43 greedy100/110/103, margin128/128/128. CE43 n256 p128 collision margin107/112/104 of128, below preregistered ambitious threshold; n1024 not completed under operational stop noted above. Stronger overall CE local scale, and higher maximum training width, no claimed RL superiority. 

## 4. Verification, artifacts, and stop
Independent [verify.py/json](verify.json) verifies every gate label through independent cycle decomposition and replays all gate predictions from stored weights; all CE scale stages and p2 collision stage outputs scored against independently computed powers, all metrics exact. 43,008 gate labels, 1,794,048 CE42 scale labels, 2,973,696 CE43 scale labels, 56,832 p2-only scale labels, 1,867,776 p2 collision stage/final labels independently checked. CE43 conditional-large input arrays reconstructed exactly from original deterministic bank seed because original serializer only stored raw inputs in native mode; saved separate scale_inputs_reconstructed.npz, audit verifies every outcome. No second full neural-forward replay claimed for all external scale paths, only native gates/scale endpoints where specified; sampled training exact all updates, action/reward digests and archived sample arrays. All raw per-stage outputs, score-only swap counts, model weights, plans and exact sample records retained. Local CPU only; no scheduler job IDs, no SSH/auth attempts after known denial.

**Retain:** actual terminal sampled RL can learn a parallel operator from scratch and removing an easy competing terminal task unlocks it at identical p2 exploration budget. **Cull:** this checkpoint as autonomous large native latent reasoner or n256+ frozen extrapolation, classical collision correction as novel method, claim RL exceeds CE. This is a particular controlled one-seed ablation backed by exact replay, not assertion of generality. No further experiments launched.
